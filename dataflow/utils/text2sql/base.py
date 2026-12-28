from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional, Tuple
from abc import ABC, abstractmethod
from dataflow import get_logger


# ============== Base Data Classes ==============
@dataclass
class DatabaseInfo:
    """Database connection information"""
    db_id: str
    db_type: str
    connection_info: Dict[str, Any]
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class QueryResult:
    """Standard query result format"""
    success: bool
    data: List[Dict[str, Any]] = field(default_factory=list)
    columns: List[str] = field(default_factory=list)
    error: Optional[str] = None
    row_count: int = 0


def result_keys(columns: List[str]) -> List[str]:
    """Retain original column metadata while making each row key unique."""
    reserved = set(columns)
    keys = []
    counts = {}
    for name in columns:
        number = counts.get(name, 0) + 1
        if number == 1:
            key = name
        else:
            key = f"{name}__{number}"
            while key in reserved:
                number += 1
                key = f"{name}__{number}"
        counts[name] = number
        keys.append(key)
    return keys


# ============== Base Database Connector ==============
class DatabaseConnectorABC(ABC):
    
    def __init__(self):
        self.logger = get_logger()
    
    @abstractmethod
    def connect(self, connection_info: Dict) -> Any:
        """Create database connection"""
        pass
    
    @abstractmethod
    def execute_query(self, connection: Any, sql: str, params: Optional[Tuple] = None) -> QueryResult:
        """Execute SQL query and return standardized result"""
        pass

    @abstractmethod
    def explain_query(self, connection: Any, sql: str, params: Optional[Tuple] = None) -> QueryResult:
        """Explain SQL query without executing it"""
        pass
    
    @abstractmethod
    def get_schema_info(self, connection: Any, db_id: Optional[str] = None) -> Dict[str, Any]:
        """Get complete database schema information"""
        pass

    @abstractmethod
    def discover_databases(self, config: Dict) -> Dict[str, DatabaseInfo]:
        """Discover available databases"""
        pass

    @abstractmethod
    def get_number_of_special_column(self, connection: Any):
        """Get number of column which has spicial meaning"""
        pass

    def validate_connection(self, connection: Any) -> bool:
        """Check if connection is still valid"""
        try:
            self.execute_query(connection, "SELECT 1")
            return True
        except Exception as e:
            self.logger.debug(f"Connection validation failed: {e}")
            return False
    
    def close(self, connection: Any):
        """Close database connection"""
        try:
            if hasattr(connection, 'close'):
                connection.close()
        except Exception as e:
            self.logger.debug(f"Error closing connection: {e}")
