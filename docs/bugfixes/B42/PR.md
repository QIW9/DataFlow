# B42 · 统一引用 SQLite 结构和样例的标识符

**Quote SQLite identifiers during schema extraction and replay**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b42-sqlite-identifiers`](https://github.com/QIW9/DataFlow/tree/fix/b42-sqlite-identifiers) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [111349e](https://github.com/QIW9/DataFlow/commit/111349e4593d610037f2fef6e9ebab948f74c426) · `111349e4593d610037f2fef6e9ebab948f74c426` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...111349e4593d610037f2fef6e9ebab948f74c426) |

## 修复说明

元数据查询、样例读取和 INSERT 对标识符的处理不一致。统一使用 SQLite 标识符引用逻辑，读取元数据或样例失败时给出明确错误。

### 验证与兼容性

用真实 SQLite 生成提示并在新连接回放，验证空格、保留字、内嵌双引号和 `O'Brien` 等值。回放范围为连接器选取的样例行。

## What changed and why

Metadata, sample reads and INSERT statements handled identifiers inconsistently. Apply the SQLite identifier quoting helper throughout and surface metadata or sample-read failures.

### Verification and compatibility

Generated prompts and replayed the DDL and samples on a new SQLite connection. Checked spaces, keywords, embedded double quotes and values such as `O'Brien`. Replay covers the connector's sampled rows.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · SQLite 3.42.0 · local files

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `1 failed in 1.09s` |
| 修复及相关测试 / Fix and related checks | `2 passed in 1.09s` |

从 `doc` 根目录运行以下命令，可复现故障并验证修复。两次运行的测试范围可在[清单](../repro/cases.json)中按 `B42` 核对。

Run from the `doc` checkout to reproduce and verify. Look up `B42` in the [manifest](../repro/cases.json) for the exact tests on each side.

```bash
python docs/bugfixes/repro/with_services.py B42
```

以下为修复分支的 pytest 命令，需先配置上述环境和相应服务。 / The underlying command runs on the fix with the listed environment and services active.

```bash
python -B -m pytest -q -ra --tb=short -p no:cacheprovider test/cpu_only/test_sqlite_identifiers.py test/cpu_only/test_text2sql_compare_missing_db.py
```

## 变更文件 / Changed files

- [`dataflow/utils/text2sql/database_connector/sqlite_connector.py`](https://github.com/QIW9/DataFlow/blob/111349e4593d610037f2fef6e9ebab948f74c426/dataflow/utils/text2sql/database_connector/sqlite_connector.py)
- [`test/cpu_only/test_sqlite_identifiers.py`](https://github.com/QIW9/DataFlow/blob/111349e4593d610037f2fef6e9ebab948f74c426/test/cpu_only/test_sqlite_identifiers.py)
