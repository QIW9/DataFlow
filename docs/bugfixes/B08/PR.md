# B08 · 统一稀疏 JSONL 的流式列结构

**Preserve declared JSONL fields in sparse streaming batches**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b08-sparse-qa`](https://github.com/QIW9/DataFlow/tree/fix/b08-sparse-qa) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [5531df6](https://github.com/QIW9/DataFlow/commit/5531df68d0b3fbceb79791bb4e154bab652691b9) · `5531df68d0b3fbceb79791bb4e154bab652691b9` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...5531df68d0b3fbceb79791bb4e154bab652691b9) |

## 修复说明

流式路径从局部记录推断列。按出现顺序预扫描 JSONL 键，按文件身份缓存字段集合，在各批重建相同的列布局并保留字符串形式的数字键。

### 验证与兼容性

分别让首、中、末行缺字段，批大小取 1 和 3，逐一比对保留 ID，另测键 `"1"`、`"2"`。首次读取会增加一次扫描，需考虑大文件的启动耗时。

## What changed and why

Local inference produced different schemas per chunk. Scan JSONL keys in encounter order, cache the schema against file identity and align each batch to it. Preserve numeric-looking keys as strings.

### Verification and compatibility

Checked surviving IDs for each missing position at batch sizes 1 and 3, plus keys `"1"` and `"2"`. Initial schema discovery incurs an extra scan and increases startup time on large files.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · pandas 2.3.3 · NumPy 1.26.4 · local filesystem

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `5 failed, 2 passed in 1.18s` |
| 修复及相关测试 / Fix and related checks | `63 passed in 1.54s` |

从 `doc` 根目录运行以下命令，可复现故障并验证修复。两次运行的测试范围可在[清单](../repro/cases.json)中按 `B08` 核对。

Run from the `doc` checkout to reproduce and verify. Look up `B08` in the [manifest](../repro/cases.json) for the exact tests on each side.

```bash
python docs/bugfixes/repro/with_services.py B08
```

以下为修复分支的 pytest 命令，需先配置上述环境和相应服务。 / The underlying command runs on the fix with the listed environment and services active.

```bash
python -B -m pytest -q -ra --tb=short -p no:cacheprovider test/cpu_only/test_sparse_qa.py test/cpu_only/test_stream_storage_record_contract.py test/cpu_only/test_jsonl_read_policy.py test/cpu_only/test_stream_storage_batch_index.py
```

## 变更文件 / Changed files

- [`dataflow/utils/storage.py`](https://github.com/QIW9/DataFlow/blob/5531df68d0b3fbceb79791bb4e154bab652691b9/dataflow/utils/storage.py)
- [`test/cpu_only/test_sparse_qa.py`](https://github.com/QIW9/DataFlow/blob/5531df68d0b3fbceb79791bb4e154bab652691b9/test/cpu_only/test_sparse_qa.py)
