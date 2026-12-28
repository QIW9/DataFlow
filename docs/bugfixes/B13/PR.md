# B13 · 在 Parquet 读取边界还原嵌套列表

**Restore nested Parquet list cells on read**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b13-parquet-lists`](https://github.com/QIW9/DataFlow/tree/fix/b13-parquet-lists) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [a74cbbc](https://github.com/QIW9/DataFlow/commit/a74cbbca4b9bafe99e149b072ddaadc0b3029a52) · `a74cbbca4b9bafe99e149b072ddaadc0b3029a52` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...a74cbbca4b9bafe99e149b072ddaadc0b3029a52) |

## 修复说明

Parquet 的数组表示与校验器要求的列表不一致。在 Parquet 读取边界递归将数组、字典和列表中的数组值还原成 Python 列表。

### 验证与兼容性

普通与延迟存储分别实跑三种格式的评估和过滤，每组保留 ID 1、3，剔除 ID 2。平面 CSV 字符串的解析不在范围内。

## What changed and why

The Parquet representation did not match the list contract of the validators. Restore arrays recursively to Python lists, including arrays nested inside mappings and sequences, at the Parquet read boundary.

### Verification and compatibility

Ran evaluation and filtering for all three formats with regular and lazy storage. Each kept IDs 1 and 3 and rejected ID 2. Parsing serialized strings in flat CSV cells is outside this change.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · PyArrow 20.0.0 · pandas 2.3.3 · Parquet

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `6 failed in 1.05s` |
| 修复及相关测试 / Fix and related checks | `165 passed in 1.81s` |

从 `doc` 根目录运行以下命令，可复现故障并验证修复。两次运行的测试范围可在[清单](../repro/cases.json)中按 `B13` 核对。

Run from the `doc` checkout to reproduce and verify. Look up `B13` in the [manifest](../repro/cases.json) for the exact tests on each side.

```bash
python docs/bugfixes/repro/with_services.py B13
```

以下为修复分支的 pytest 命令，需先配置上述环境和相应服务。 / The underlying command runs on the fix with the listed environment and services active.

```bash
python -B -m pytest -q -ra --tb=short -p no:cacheprovider test/cpu_only/test_parquet_lists.py test/cpu_only/test_storage_array_cells.py test/cpu_only/test_training_conversations.py test/cpu_only/test_training_data_preparation.py test/cpu_only/test_storage_format_contract.py
```

## 变更文件 / Changed files

- [`dataflow/utils/storage.py`](https://github.com/QIW9/DataFlow/blob/a74cbbca4b9bafe99e149b072ddaadc0b3029a52/dataflow/utils/storage.py)
- [`test/cpu_only/test_parquet_lists.py`](https://github.com/QIW9/DataFlow/blob/a74cbbca4b9bafe99e149b072ddaadc0b3029a52/test/cpu_only/test_parquet_lists.py)
