# B41 · 保留 SQLite 重名结果列及列数

**Retain duplicate column values in SQLite results**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b41-duplicate-sql-columns`](https://github.com/QIW9/DataFlow/tree/fix/b41-duplicate-sql-columns) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [44880bc](https://github.com/QIW9/DataFlow/commit/44880bc0ada3020fe5c8c2caed1e0dba2c496a4e) · `44880bc0ada3020fe5c8c2caed1e0dba2c496a4e` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...44880bc0ada3020fe5c8c2caed1e0dba2c496a4e) |

## 修复说明

用列名直接构造字典导致后值覆盖前值。保留原始列元数据，为重复行键生成避让已有名称的 `__N` 后缀，比较列名时计入重复次数。

### 验证与兼容性

两种连接器都实测同名异值、相同查询、不同列数及预先存在 `id__2` 的情况，逐列回读数值与空值。依赖旧覆盖行为的代码需要读取新的行键。

## What changed and why

Building a dictionary from column names overwrote preceding values. Retain original metadata, generate collision-free `__N` row keys and compare column multiplicities.

### Verification and compatibility

Both connectors covered duplicate labels with changed values, identical queries, differing column counts and an existing `id__2`. Checked values and nulls in order. Consumers of duplicate labels should use the new row keys.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · SQLite 3.42.0 · sqlite-vec 0.1.9

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `2 failed in 0.37s` |
| 修复及相关测试 / Fix and related checks | `3 passed in 0.37s` |

从 `doc` 根目录运行以下命令，可复现故障并验证修复。两次运行的测试范围可在[清单](../repro/cases.json)中按 `B41` 核对。

Run from the `doc` checkout to reproduce and verify. Look up `B41` in the [manifest](../repro/cases.json) for the exact tests on each side.

```bash
python docs/bugfixes/repro/with_services.py B41
```

以下为修复分支的 pytest 命令，需先配置上述环境和相应服务。 / The underlying command runs on the fix with the listed environment and services active.

```bash
python -B -m pytest -q -ra --tb=short -p no:cacheprovider test/cpu_only/test_duplicate_sql_columns.py test/cpu_only/test_text2sql_compare_missing_db.py
```

## 变更文件 / Changed files

- [`dataflow/utils/text2sql/base.py`](https://github.com/QIW9/DataFlow/blob/44880bc0ada3020fe5c8c2caed1e0dba2c496a4e/dataflow/utils/text2sql/base.py)
- [`dataflow/utils/text2sql/database_connector/sqlite_connector.py`](https://github.com/QIW9/DataFlow/blob/44880bc0ada3020fe5c8c2caed1e0dba2c496a4e/dataflow/utils/text2sql/database_connector/sqlite_connector.py)
- [`dataflow/utils/text2sql/database_connector/sqlite_vec_connector.py`](https://github.com/QIW9/DataFlow/blob/44880bc0ada3020fe5c8c2caed1e0dba2c496a4e/dataflow/utils/text2sql/database_connector/sqlite_vec_connector.py)
- [`dataflow/utils/text2sql/database_manager.py`](https://github.com/QIW9/DataFlow/blob/44880bc0ada3020fe5c8c2caed1e0dba2c496a4e/dataflow/utils/text2sql/database_manager.py)
- [`test/cpu_only/test_duplicate_sql_columns.py`](https://github.com/QIW9/DataFlow/blob/44880bc0ada3020fe5c8c2caed1e0dba2c496a4e/test/cpu_only/test_duplicate_sql_columns.py)
