# B31 · 构造提示时跳过缺失文本

**Skip missing inputs without sending literal nan**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b31-missing-text`](https://github.com/QIW9/DataFlow/tree/fix/b31-missing-text) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [96ce7db](https://github.com/QIW9/DataFlow/commit/96ce7db626205a188ef9d7be7b4e39bd7a01fad7) · `96ce7db626205a188ef9d7be7b4e39bd7a01fad7` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...96ce7db626205a188ef9d7be7b4e39bd7a01fad7) |

## 修复说明

pandas 的缺失标记通过真值检查后被转为字符串。在生成和改写路径中，先对标量做缺失检查，再构造提示。

### 验证与兼容性

四种格式与算子组合只发送两条有效文本，响应对应 ID 1、3，中间行仍在。另测 JSONL 中真实字符串 nan 收到一次请求。CSV 的缺值解析仍遵循读取器设置。

## What changed and why

A missing pandas scalar passed a truth test and was stringified. Check scalar missingness before constructing prompts in the generator and refiner.

### Verification and compatibility

All four format and operator combinations sent only the two real inputs. Replies aligned with IDs 1 and 3 and the middle row remained. A literal nan in JSONL caused one request. CSV missing-value inference still follows the reader.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · Qwen2.5-0.5B-Instruct · Transformers 4.57.6 · loopback HTTP

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `4 failed, 1 passed in 30.76s` |
| 修复及相关测试 / Fix and related checks | `25 passed in 25.55s` |

从 `doc` 根目录运行以下命令，可复现故障并验证修复。两次运行的测试范围可在[清单](../repro/cases.json)中按 `B31` 核对。

Run from the `doc` checkout to reproduce and verify. Look up `B31` in the [manifest](../repro/cases.json) for the exact tests on each side.

```bash
python docs/bugfixes/repro/with_services.py B31
```

以下为修复分支的 pytest 命令，需先配置上述环境和相应服务。 / The underlying command runs on the fix with the listed environment and services active.

```bash
python -B -m pytest -q -ra --tb=short -p no:cacheprovider test/cpu_only/test_missing_text.py test/cpu_only/test_core_text_empty_row_alignment.py test/cpu_only/test_prompted_generator_failure_propagation.py
```

## 变更文件 / Changed files

- [`dataflow/operators/core_text/generate/prompted_generator.py`](https://github.com/QIW9/DataFlow/blob/96ce7db626205a188ef9d7be7b4e39bd7a01fad7/dataflow/operators/core_text/generate/prompted_generator.py)
- [`dataflow/operators/core_text/refine/prompted_refiner.py`](https://github.com/QIW9/DataFlow/blob/96ce7db626205a188ef9d7be7b4e39bd7a01fad7/dataflow/operators/core_text/refine/prompted_refiner.py)
- [`test/cpu_only/test_missing_text.py`](https://github.com/QIW9/DataFlow/blob/96ce7db626205a188ef9d7be7b4e39bd7a01fad7/test/cpu_only/test_missing_text.py)
