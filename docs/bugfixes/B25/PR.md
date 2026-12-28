# B25 · 识别中文句号、问号和感叹号

**Recognize Chinese sentence delimiters**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b25-sentence-endings`](https://github.com/QIW9/DataFlow/tree/fix/b25-sentence-endings) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [47729db](https://github.com/QIW9/DataFlow/commit/47729dbf54ab3d10b7f7532181a9e35df98d5721) · `47729dbf54ab3d10b7f7532181a9e35df98d5721` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...47729dbf54ab3d10b7f7532181a9e35df98d5721) |

## 修复说明

句子拆分表达式只含半角结尾符。在现有拆分规则中加入 `。！？` 并沿用空片段处理。

### 验证与兼容性

混合标点样本也通过，`单句。` 与 `甲！？乙。` 均未达到阈值。规则仍基于标点分段。

## What changed and why

The split expression only covered ASCII endings. Add `。！？` and retain the existing handling of empty segments.

### Verification and compatibility

Mixed punctuation also passed. `单句。` and `甲！？乙。` stayed below the threshold. Counting remains delimiter-based.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · pandas 2.3.3 · local JSONL

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `1 failed in 3.12s` |
| 修复及相关测试 / Fix and related checks | `21 passed in 3.17s` |

从 `doc` 根目录运行以下命令，可复现故障并验证修复。两次运行的测试范围可在[清单](../repro/cases.json)中按 `B25` 核对。

Run from the `doc` checkout to reproduce and verify. Look up `B25` in the [manifest](../repro/cases.json) for the exact tests on each side.

```bash
python docs/bugfixes/repro/with_services.py B25
```

以下为修复分支的 pytest 命令，需先配置上述环境和相应服务。 / The underlying command runs on the fix with the listed environment and services active.

```bash
python -B -m pytest -q -ra --tb=short -p no:cacheprovider test/cpu_only/test_sentence_endings.py test/cpu_only/test_rule_based_filter_missing_values.py
```

## 变更文件 / Changed files

- [`dataflow/operators/general_text/filter/rule_based_filter.py`](https://github.com/QIW9/DataFlow/blob/47729dbf54ab3d10b7f7532181a9e35df98d5721/dataflow/operators/general_text/filter/rule_based_filter.py)
- [`test/cpu_only/test_sentence_endings.py`](https://github.com/QIW9/DataFlow/blob/47729dbf54ab3d10b7f7532181a9e35df98d5721/test/cpu_only/test_sentence_endings.py)
