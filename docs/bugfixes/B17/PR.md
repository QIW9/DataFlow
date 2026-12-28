# B17 · 允许文件存储写入并回读空列表

**Accept empty list writes without indexing the first row**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b17-empty-list`](https://github.com/QIW9/DataFlow/tree/fix/b17-empty-list) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [66853da](https://github.com/QIW9/DataFlow/commit/66853dab4a0994d4bfdcf8f6afc458e9259190f9) · `66853dab4a0994d4bfdcf8f6afc458e9259190f9` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...66853dab4a0994d4bfdcf8f6afc458e9259190f9) |

## 修复说明

在按元素类型分派前识别空列表并创建空表。无列 CSV 生成零字节中间文件，回读中间结果时将其识别为空表。

### 验证与兼容性

两类存储分别测试 JSON、JSONL、CSV、Parquet，延迟路径显式刷盘后均由新实例回读。空列表没有可推断的列结构。

## What changed and why

Handle empty lists before inspecting element types. Materialize an empty frame, write zero bytes for CSV without columns and recognize that intermediate representation on read.

### Verification and compatibility

Reopened JSON, JSONL, CSV and Parquet with new instances for both storage types, explicitly flushing the lazy writer. An empty list carries no inferred schema.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · pandas 2.3.3 · NumPy 1.26.4 · local filesystem

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `8 failed in 1.07s` |
| 修复及相关测试 / Fix and related checks | `44 passed in 1.27s` |

从 `doc` 根目录运行以下命令，可复现故障并验证修复。两次运行的测试范围可在[清单](../repro/cases.json)中按 `B17` 核对。

Run from the `doc` checkout to reproduce and verify. Look up `B17` in the [manifest](../repro/cases.json) for the exact tests on each side.

```bash
python docs/bugfixes/repro/with_services.py B17
```

以下为修复分支的 pytest 命令，需先配置上述环境和相应服务。 / The underlying command runs on the fix with the listed environment and services active.

```bash
python -B -m pytest -q -ra --tb=short -p no:cacheprovider test/cpu_only/test_empty_list.py test/cpu_only/test_batched_storage_zero_row_contract.py test/cpu_only/test_lazy_storage_dataframe_write.py test/cpu_only/test_storage_format_contract.py
```

## 变更文件 / Changed files

- [`dataflow/utils/storage.py`](https://github.com/QIW9/DataFlow/blob/66853dab4a0994d4bfdcf8f6afc458e9259190f9/dataflow/utils/storage.py)
- [`test/cpu_only/test_empty_list.py`](https://github.com/QIW9/DataFlow/blob/66853dab4a0994d4bfdcf8f6afc458e9259190f9/test/cpu_only/test_empty_list.py)
