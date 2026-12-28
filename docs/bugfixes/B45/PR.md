# B45 · 在 SQL 预处理前跳过无效单元格

**Reject invalid SQL cells without aborting valid rows**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b45-null-sql`](https://github.com/QIW9/DataFlow/tree/fix/b45-null-sql) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [621e8ce](https://github.com/QIW9/DataFlow/commit/621e8cee7087bc3e5872c65060167088a59e7532) · `621e8cee7087bc3e5872c65060167088a59e7532` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...621e8cee7087bc3e5872c65060167088a59e7532) |

## 修复说明

在进入字符串正则和 SQL 处理之前检查类型与空白，非字符串或空文本按无效行处理。

### 验证与兼容性

两个过滤器分别输入空值、数字、空串和非法语句，八种组合均仅保留 ID 0、2。验证使用真实 SQLite 数据库。

## What changed and why

Validate type and nonblank content before applying string expressions or processing SQL. Treat a non-string or empty query as an invalid row.

### Verification and compatibility

Ran both filters against a real SQLite database with a null, number, empty string and invalid statement. All eight combinations kept only IDs 0 and 2.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · SQLite 3.42.0 · local files

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `4 failed, 4 passed in 3.52s` |
| 修复及相关测试 / Fix and related checks | `9 passed in 2.78s` |

从 `doc` 根目录运行以下命令，可复现故障并验证修复。两次运行的测试范围可在[清单](../repro/cases.json)中按 `B45` 核对。

Run from the `doc` checkout to reproduce and verify. Look up `B45` in the [manifest](../repro/cases.json) for the exact tests on each side.

```bash
python docs/bugfixes/repro/with_services.py B45
```

以下为修复分支的 pytest 命令，需先配置上述环境和相应服务。 / The underlying command runs on the fix with the listed environment and services active.

```bash
python -B -m pytest -q -ra --tb=short -p no:cacheprovider test/cpu_only/test_null_sql.py test/cpu_only/test_text2sql_compare_missing_db.py
```

## 变更文件 / Changed files

- [`dataflow/operators/text2sql/filter/sql_executability_filter.py`](https://github.com/QIW9/DataFlow/blob/621e8cee7087bc3e5872c65060167088a59e7532/dataflow/operators/text2sql/filter/sql_executability_filter.py)
- [`dataflow/operators/text2sql/filter/sql_execution_filter.py`](https://github.com/QIW9/DataFlow/blob/621e8cee7087bc3e5872c65060167088a59e7532/dataflow/operators/text2sql/filter/sql_execution_filter.py)
- [`test/cpu_only/test_null_sql.py`](https://github.com/QIW9/DataFlow/blob/621e8cee7087bc3e5872c65060167088a59e7532/test/cpu_only/test_null_sql.py)
