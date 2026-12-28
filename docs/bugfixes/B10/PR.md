# B10 · 保留 JSON 与 JSONL 浮点精度

**Round-trip small and high-precision JSON numbers**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b10-json-precision`](https://github.com/QIW9/DataFlow/tree/fix/b10-json-precision) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [ef3f0f3](https://github.com/QIW9/DataFlow/commit/ef3f0f30ff96bf97d636fd82eab2e0c23bbc6c8b) · `ef3f0f30ff96bf97d636fd82eab2e0c23bbc6c8b` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...ef3f0f30ff96bf97d636fd82eab2e0c23bbc6c8b) |

## 修复说明

原写入器按 pandas 默认精度舍入，清洗阶段又会把缺失标记转为字符串。保留标记直到写入阶段。启用精确浮点读取，逐条使用 Python JSON 编码器写出，递归将非有限值和缺失标记转为 `null`。

### 验证与兼容性

对照正负微小数、长小数、0.1、嵌套权重、中文、NaN 与无穷值。另用列表和对象列对照 pandas 缺失标记与真实字符串 `"<NA>"`、`"NaT"` 和 `"nan"`。验证的是数值往返，空白格式和十进制原始字面量可能变化。

## What changed and why

The pandas writer rounded to its default precision and cleanup stringified missing sentinels. Preserve the sentinels until serialization. Use precise float parsing and Python's per-record JSON encoder. Recursively convert non-finite and missing values to `null`.

### Verification and compatibility

Checked positive and negative small numbers, long fractions, 0.1, nested weights, Chinese text, NaN and infinity. Also checked pandas missing sentinels alongside the literal strings `"<NA>"`, `"NaT"` and `"nan"` in lists and object columns. Numeric values round-trip. Whitespace and original decimal spellings can change.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · pandas 2.3.3 · NumPy 1.26.4 · local filesystem

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `17 failed in 1.07s` |
| 修复及相关测试 / Fix and related checks | `109 passed in 9.06s` |

从 `doc` 根目录运行以下命令，可复现故障并验证修复。两次运行的测试范围可在[清单](../repro/cases.json)中按 `B10` 核对。

Run from the `doc` checkout to reproduce and verify. Look up `B10` in the [manifest](../repro/cases.json) for the exact tests on each side.

```bash
python docs/bugfixes/repro/with_services.py B10
```

以下为修复分支的 pytest 命令，需先配置上述环境和相应服务。 / The underlying command runs on the fix with the listed environment and services active.

```bash
python -B -m pytest -q -ra --tb=short -p no:cacheprovider test/cpu_only/test_json_precision.py test/cpu_only/test_json_storage_value_types.py test/cpu_only/test_jsonl_read_policy.py test/cpu_only/test_storage_array_cells.py test/cpu_only/test_stream_storage_record_contract.py test/cpu_only/test_pipeline_enhanced_checkpoint.py test/cpu_only/test_lazy_file_storage_two_flush_order.py
```

## 变更文件 / Changed files

- [`dataflow/utils/storage.py`](https://github.com/QIW9/DataFlow/blob/ef3f0f30ff96bf97d636fd82eab2e0c23bbc6c8b/dataflow/utils/storage.py)
- [`test/cpu_only/test_json_precision.py`](https://github.com/QIW9/DataFlow/blob/ef3f0f30ff96bf97d636fd82eab2e0c23bbc6c8b/test/cpu_only/test_json_precision.py)
