from typing import Dict, List, Optional, Any, Tuple
from contextlib import contextmanager
from concurrent.futures import ThreadPoolExecutor, wait
import math
import sqlite3
import threading
import hashlib
import time
import os
import json
import re
from dataflow import get_logger
from .base import DatabaseInfo, QueryResult
from .database_connector.sqlite_connector import SQLiteConnector
from .database_connector.sqlite_vec_connector import SQLiteVecConnector
from .database_connector.mysql_connector import MySQLConnector
from dataflow.core import LLMServingABC


# ============== Cache Manager ==============
class CacheManager:
    
    def __init__(self, max_size: int = 100, ttl: int = 1800):
        self.max_size = max_size
        self.ttl = ttl
        self._cache = {}
        self._timestamps = {}
        self._lock = threading.RLock()
        self._last_cleanup = time.time() 
    
    def _make_key(self, *args) -> str:
        """Generate cache key from arguments"""
        key_str = '|'.join(str(arg) for arg in args)
        return hashlib.md5(key_str.encode()).hexdigest()
    
    def get(self, *args) -> Optional[Any]:
        """Get value from cache"""
        key = self._make_key(*args)
        with self._lock:
            current_time = time.time()
            if current_time - self._last_cleanup > 300:  
                self._cleanup_expired()
                self._last_cleanup = current_time
            
            if key in self._cache:
                if current_time - self._timestamps[key] < self.ttl:
                    return self._cache[key]
                else:
                    del self._cache[key]
                    del self._timestamps[key]
        return None
    
    def set(self, value: Any, *args):
        """Set value in cache"""
        key = self._make_key(*args)
        with self._lock:
            if len(self._cache) >= self.max_size:
                items_to_remove = len(self._cache) - self.max_size + 1
                oldest = sorted(self._timestamps.items(), key=lambda x: x[1])[:items_to_remove]
                for old_key, _ in oldest:
                    del self._cache[old_key]
                    del self._timestamps[old_key]
            
            self._cache[key] = value
            self._timestamps[key] = time.time()
    
    def clear(self):
        """Clear all cache entries"""
        with self._lock:
            self._cache.clear()
            self._timestamps.clear()
    
    def _cleanup_expired(self):
        """Clean up expired cache entries"""
        current_time = time.time()
        expired_keys = [
            key for key, timestamp in self._timestamps.items()
            if current_time - timestamp >= self.ttl
        ]
        for key in expired_keys:
            del self._cache[key]
            del self._timestamps[key]


# ============== Database Manager ==============
class DatabaseManager:
    _LEMBED_PATTERN = re.compile(
        r"lembed\s*\(\s*(['\"]?)[^,]*?\1\s*,\s*(['\"])(.*?)\2\s*\)",
        re.IGNORECASE | re.DOTALL
    )
    
    # Registry of available connectors
    # You must add the database connector class here if you want to support a new database type
    CONNECTORS = {
        'sqlite': SQLiteConnector,
        'mysql': MySQLConnector,
        'sqlite-vec': SQLiteVecConnector,
        # Add new database types here
        # 'postgres': PostgresConnector
    }
    
    def __init__(self, db_type: str = "sqlite", config: Optional[Dict] = None,
                 embedding_serving: Optional[LLMServingABC] = None):
        self.db_type = db_type.lower()
        self.config = config or {}
        self.embedding_serving = embedding_serving
        self._embedding_cache: Dict[str, List[float]] = {}

        self.logger = get_logger()
        default_workers = 20
        self.max_connections_per_db = 3
        self.max_workers = 20
        self.query_timeout = 5
        
        if self.db_type not in self.CONNECTORS:
            raise ValueError(f"Unsupported database type: {self.db_type}")
        
        self.connector = self.CONNECTORS[self.db_type]()
        self.databases = {}
        self.cache = CacheManager()
        
        self._discover_databases()


    # ============== Database Discovery ==============

    def _discover_databases(self):
        """Traverse to discover all available databases"""
        self.databases = self.connector.discover_databases(self.config)


    # ============== Connection Management ==============
    
    @contextmanager
    def get_connection(self, db_id: str):
        if db_id not in self.databases:
            raise ValueError(f"Database '{db_id}' not found")
        
        conn = None
        try:
            conn = self.connector.connect(self.databases[db_id].connection_info)
            yield conn
        except Exception as e:
            self.logger.error(f"Connection error for database '{db_id}': {e}")
            raise
        finally:
            if conn:
                try:
                    self.connector.close(conn)
                except Exception as e:
                    self.logger.error(f"Error closing connection: {e}")
    
    # ============== SQL Execution ==============
    def batch_compare_queries(self, query_triples: List[Tuple[str, str, str]]) -> List[Dict[str, Any]]:
        """
        Compare multiple pairs of queries across different databases in parallel.
        """
        comparisons = [None] * len(query_triples)
        all_queries = []
        positions = []
        for idx, (db_id, gold_sql, pred_sql) in enumerate(query_triples):
            # A missing database only invalidates its own comparisons.
            if not self.database_exists(db_id):
                comparisons[idx] = self._create_error_result(f"Database '{db_id}' not found")
                continue
            positions.append(idx)
            all_queries.extend([
                (db_id, gold_sql),
                (db_id, pred_sql)
            ])
        
        # Batch execute all queries
        all_results = self.batch_execute_queries(all_queries)
        
        # Group results by comparison pairs
        for i, idx in enumerate(positions):
            result1 = all_results[2*i]
            result2 = all_results[2*i + 1]
            comparisons[idx] = self.compare_results(result1, result2)

        return comparisons

    def batch_execute_queries(self, queries: List[Tuple[str, str]]) -> List[QueryResult]:
        return self._run_batch(queries, self.connector.execute_query)

    def batch_explain_queries(self, queries: List[Tuple[str, str]]) -> List[QueryResult]:
        return self._run_batch(queries, self.connector.explain_query)

    def _run_batch(self, queries, action):
        """Only the caller publishes results. A late worker cannot mutate them."""
        if not queries:
            return []
        timeout = float(self.query_timeout)
        if not math.isfinite(timeout) or timeout <= 0:
            raise ValueError("query_timeout must be positive")
        results = [QueryResult(success=False, error="Query timed out") for _ in queries]
        semaphores = {db: threading.Semaphore(self.max_connections_per_db) for db, _ in queries}
        # Preserve the batch budget for queued work. Each running query also
        # gets its own deadline so a lock cannot consume the entire budget.
        batch_deadline = time.monotonic() + timeout * len(queries)

        def run(db_id, sql):
            with semaphores[db_id]:
                deadline = min(batch_deadline, time.monotonic() + timeout)
                if time.monotonic() >= deadline:
                    return None
                try:
                    with self.get_connection(db_id) as conn:
                        remaining = deadline - time.monotonic()
                        if remaining <= 0:
                            return None
                        if isinstance(conn, sqlite3.Connection):
                            # SQLite does not invoke the progress callback while
                            # waiting on another connection's transaction lock.
                            conn.execute(f"PRAGMA busy_timeout = {int(remaining * 1000)}")
                            conn.set_progress_handler(lambda: time.monotonic() >= deadline, 1000)
                        result = action(conn, sql)
                        if (isinstance(conn, sqlite3.Connection) and not result.success
                                and result.error == "database is locked"
                                and time.monotonic() + 0.001 >= deadline):
                            # busy_timeout is rounded down to milliseconds.
                            return None
                except Exception as exc:
                    result = QueryResult(success=False, error=f"{type(exc).__name__}: {exc}")
                if time.monotonic() >= deadline:
                    return None
                return result

        executor = ThreadPoolExecutor(max_workers=self.max_workers)
        futures = {}
        try:
            for idx, (db_id, sql) in enumerate(queries):
                if time.monotonic() >= batch_deadline:
                    break
                try:
                    statement = self._preprocess_sql_for_execution(sql)
                except Exception as exc:
                    results[idx] = QueryResult(success=False, error=f"Preprocessing error: {exc}")
                    continue
                futures[executor.submit(run, db_id, statement)] = idx

            done, pending = wait(futures, timeout=max(0, batch_deadline - time.monotonic()))
            for future in done:
                result = future.result()
                if result is not None:
                    results[futures[future]] = result
            if pending:
                self.logger.warning("Batch execution timed out")
        finally:
            # The executor context manager would wait for running drivers
            # even when their results have already been discarded.
            executor.shutdown(wait=False, cancel_futures=True)
        return results

    def compare_queries(self, db_id: str, sql1: str, sql2: str) -> Dict[str, Any]:
        """Compare results of two SQL queries"""
        results = self.batch_execute_queries([(db_id, sql1), (db_id, sql2)])
        return self.compare_results(results[0], results[1])


    def compare_results(self, result1: QueryResult, result2: QueryResult) -> Dict[str, Any]:
        """Compare two query results"""
        comparison = {
            'equal': False,
            'differences': [],
            'result1_success': result1.success,
            'result2_success': result2.success,
        }
        
        if not result1.success or not result2.success:
            if not result1.success:
                comparison['differences'].append(f'Query 1 failed: {result1.error}')
            if not result2.success:
                comparison['differences'].append(f'Query 2 failed: {result2.error}')
            return comparison
        
        # Compare row counts
        if result1.row_count != result2.row_count:
            comparison['differences'].append(
                f'Row count mismatch: {result1.row_count} vs {result2.row_count}'
            )
            return comparison
        
        # Compare columns
        if set(result1.columns) != set(result2.columns):
            comparison['differences'].append(
                f'Column mismatch: {result1.columns} vs {result2.columns}'
            )
            return comparison
        
        # Compare data - use a simpler approach that avoids None comparison issues
        def normalize_row(row):
            """Normalize row data, converting None to empty string to avoid comparison issues"""
            normalized_items = []
            for k, v in row.items():
                # Convert None to empty string to avoid comparison issues
                normalized_value = "" if v is None else str(v)
                normalized_items.append((k, normalized_value))
            return tuple(sorted(normalized_items))
        
        data1 = sorted([normalize_row(row) for row in result1.data])
        data2 = sorted([normalize_row(row) for row in result2.data])
        
        if data1 == data2:
            comparison['equal'] = True
        else:
            for i, (row1, row2) in enumerate(zip(data1, data2)):
                if row1 != row2:
                    comparison['differences'].append(f'Row {i} differs: {dict(row1)} vs {dict(row2)}')
                    if len(comparison['differences']) >= 10:
                        comparison['differences'].append('... and more differences')
                        break
        
        return comparison


    # ============== Schema Generation ==============
    # In our application case, only create_statements and insert_statements are needed
    # You can add more schema generation methods here if needed
    
    def _get_schema(self, db_id: str) -> Dict[str, Any]:
        schema_cache = self.cache.get('schema', db_id)
        if schema_cache:
            return schema_cache
        
        with self.get_connection(db_id) as conn:
            schema = self.connector.get_schema_info(conn, db_id=db_id)
            self.cache.set(schema, 'schema', db_id)
            return schema

    def _get_create_statements(self, schema: Dict[str, Any]) -> List[str]:
        create_statement_list = [table_info['create_statement'] for table_info in schema['tables'].values()]
        return create_statement_list

    def _get_insert_statements(self, schema: Dict[str, Any]) -> List[str]:
        insert_statement_list = []
        for table_info in schema['tables'].values():
            insert_statements_for_table = table_info.get('insert_statement')
            if insert_statements_for_table:
                insert_statement_list.extend(insert_statements_for_table)
                
        return insert_statement_list

    def get_create_statements_and_insert_statements(self, db_id: str) -> tuple:
        if not self.database_exists(db_id):
            raise ValueError(f"Database '{db_id}' not found")

        schema = self._get_schema(db_id)
        create_statements = self._get_create_statements(schema)
        insert_statements = self._get_insert_statements(schema)
        return (create_statements, insert_statements)

    def get_db_details(self, db_id: str) -> str:
        if not self.database_exists(db_id):
            raise ValueError(f"Database '{db_id}' not found")
        schema = self._get_schema(db_id)
        return schema['db_details']


    # ============== Utility Methods ==============
    def database_exists(self, db_id: str) -> bool:
        """Check if database exists"""
        return db_id in self.databases

    def list_databases(self) -> List[str]:
        """List all available databases"""
        return list(self.databases.keys())

    def _create_error_result(self, error_msg: str) -> Dict[str, Any]:
        """Create standardized error result"""
        return {
            'equal': False,
            'differences': [error_msg],
            'result1_success': False,
            'result2_success': False,
        }
    
    def _get_embedding_vector(self, text: str) -> List[float]:
        if text in self._embedding_cache:
            return self._embedding_cache[text]

        if not self.embedding_serving:
            raise RuntimeError("Embedding serving is not configured.")

        vectors = self.embedding_serving.generate_embedding_from_input([text])
        if not vectors:
            raise RuntimeError("Embedding serving returned empty result.")

        embedding = vectors[0]
        self._embedding_cache[text] = embedding
        return embedding

    def _preprocess_sql_for_execution(self, sql: str) -> str:
        if not sql or self.embedding_serving is None or self.db_type != 'sqlite-vec':
            return sql

        def replacer(match: re.Match) -> str:
            text = match.group(3)
            embedding = self._get_embedding_vector(text)
            return "'" + json.dumps(embedding, ensure_ascii=False) + "'"

        return self._LEMBED_PATTERN.sub(replacer, sql)
