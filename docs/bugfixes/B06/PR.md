# B06 · 按顺序合并 BatchWrapper 各批实际输出

**Concatenate actual outputs from independent batches**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b06-batch-wrapper`](https://github.com/QIW9/DataFlow/tree/fix/b06-batch-wrapper) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [a0512ae](https://github.com/QIW9/DataFlow/commit/a0512ae7471e9e511363d34f9010650b845af553) · `a0512ae7471e9e511363d34f9010650b845af553` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...a0512ae7471e9e511363d34f9010650b845af553) |

## 修复说明

按索引写回原表无法删除记录，还会污染下一批的输入列。从固定输入复制各批，收集算子实际写出的结果，按批次顺序合并并重建行索引。切批时一并切分来源位置，并把外层偏移和批次起点传给评估器。

### 验证与兼容性

开关缓存时逐字段比对直接运行的结果。首版在 ID 4 的错误中仍报告第 2 行，现已修复。外层每批 3 行、内层每批 2 行并跳过一条坏 JSON 时，错误指向逻辑行 2、4、6、8 和物理行 2、5、7、9。输出使用连续索引，持久行标识应保存在数据列中。

## What changed and why

Index-based updates retained dropped records and mutated the next input schema. Copy each slice of a stable source, collect the actual operator outputs and concatenate in batch order with a fresh index. Slice source locations with the rows and pass the outer offset plus the slice start to the evaluator.

### Verification and compatibility

Compared every field with direct execution with caching on and off. The first fix still reported row 2 for ID 4. Now, with outer batches of three, inner batches of two and one malformed JSON line, errors reference logical rows 2, 4, 6 and 8 and physical lines 2, 5, 7 and 9. The result has a fresh range index, so keep persistent IDs in a data column.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · pandas 2.3.3 · NumPy 1.26.4 · local filesystem

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `6 failed in 1.02s` |
| 修复及相关测试 / Fix and related checks | `8 passed in 0.99s` |

从 `doc` 根目录运行以下命令，可复现故障并验证修复。两次运行的测试范围可在[清单](../repro/cases.json)中按 `B06` 核对。

Run from the `doc` checkout to reproduce and verify. Look up `B06` in the [manifest](../repro/cases.json) for the exact tests on each side.

```bash
python docs/bugfixes/repro/with_services.py B06
```

以下为修复分支的 pytest 命令，需先配置上述环境和相应服务。 / The underlying command runs on the fix with the listed environment and services active.

```bash
python -B -m pytest -q -ra --tb=short -p no:cacheprovider test/cpu_only/test_batch_wrapper.py test/cpu_only/test_batch_wrapper_dummy_storage.py
```

## 变更文件 / Changed files

- [`dataflow/utils/training_operator_batch.py`](https://github.com/QIW9/DataFlow/blob/a0512ae7471e9e511363d34f9010650b845af553/dataflow/utils/training_operator_batch.py)
- [`dataflow/wrapper/batch_wrapper.py`](https://github.com/QIW9/DataFlow/blob/a0512ae7471e9e511363d34f9010650b845af553/dataflow/wrapper/batch_wrapper.py)
- [`test/cpu_only/test_batch_wrapper.py`](https://github.com/QIW9/DataFlow/blob/a0512ae7471e9e511363d34f9010650b845af553/test/cpu_only/test_batch_wrapper.py)
