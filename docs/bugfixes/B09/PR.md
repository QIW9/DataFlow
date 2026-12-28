# B09 · 保留可空整数列中的大整数 ID

**Preserve nullable integer identifiers when reading JSONL**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b09-nullable-integers`](https://github.com/QIW9/DataFlow/tree/fix/b09-nullable-integers) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [ec2be59](https://github.com/QIW9/DataFlow/commit/ec2be5971f180321a948b609e29af28c527f5e78) · `ec2be5971f180321a948b609e29af28c527f5e78` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...ec2be5971f180321a948b609e29af28c527f5e78) |

## 修复说明

空值使数值列提升为浮点，随后转型无法恢复低位。先用 Python JSON 解码器取得原值，以原始对象重建含大整数的列，并在清理数据时避免再次推断为浮点。

### 验证与兼容性

四类文件存储分别开关读取策略，另测 JSON 数组。按顺序比对数值、类型和空值。相关列可能成为 `object` 类型，已在上游舍入的数据无法还原。

## What changed and why

Missing values promoted IDs to floats and a later cast could not recover lost bits. Decode records with Python's JSON reader, reconstruct large-integer columns from the original objects and preserve them during cleanup.

### Verification and compatibility

Exercised four storage classes with and without the read policy, plus JSON arrays. Compared values, types and nulls in order. Affected columns may use `object` dtype. Values rounded before ingestion cannot be recovered.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · pandas 2.3.3 · NumPy 1.26.4 · local filesystem

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `10 failed in 1.05s` |
| 修复及相关测试 / Fix and related checks | `100 passed in 3.03s` |

从 `doc` 根目录运行以下命令，可复现故障并验证修复。两次运行的测试范围可在[清单](../repro/cases.json)中按 `B09` 核对。

Run from the `doc` checkout to reproduce and verify. Look up `B09` in the [manifest](../repro/cases.json) for the exact tests on each side.

```bash
python docs/bugfixes/repro/with_services.py B09
```

以下为修复分支的 pytest 命令，需先配置上述环境和相应服务。 / The underlying command runs on the fix with the listed environment and services active.

```bash
python -B -m pytest -q -ra --tb=short -p no:cacheprovider test/cpu_only/test_nullable_integers.py test/cpu_only/test_json_storage_value_types.py test/cpu_only/test_jsonl_read_policy.py test/cpu_only/test_storage_array_cells.py test/cpu_only/test_stream_storage_record_contract.py test/cpu_only/test_pipeline_enhanced_checkpoint.py
```

## 变更文件 / Changed files

- [`dataflow/utils/jsonl_reader.py`](https://github.com/QIW9/DataFlow/blob/ec2be5971f180321a948b609e29af28c527f5e78/dataflow/utils/jsonl_reader.py)
- [`dataflow/utils/storage.py`](https://github.com/QIW9/DataFlow/blob/ec2be5971f180321a948b609e29af28c527f5e78/dataflow/utils/storage.py)
- [`test/cpu_only/test_nullable_integers.py`](https://github.com/QIW9/DataFlow/blob/ec2be5971f180321a948b609e29af28c527f5e78/test/cpu_only/test_nullable_integers.py)
