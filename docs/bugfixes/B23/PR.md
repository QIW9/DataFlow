# B23 · 对不足分段长度的文本按整串去重

**Preserve distinct documents shorter than the segment count**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b23-short-ngram`](https://github.com/QIW9/DataFlow/tree/fix/b23-short-ngram) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [cc5df2d](https://github.com/QIW9/DataFlow/commit/cc5df2d91241c31cd707d7023a8d038b78805b77) · `cc5df2d91241c31cd707d7023a8d038b78805b77` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...cc5df2d91241c31cd707d7023a8d038b78805b77) |

## 修复说明

短于分段数时整除得到零，所有片段都为空。用独立集合对短文本按整串去重，其余文本把整除余数并入末段。

### 验证与兼容性

分段数取 3 和 5，混入重复的 A、ABCDE 和中文短词，核对保留的原始 ID。短文本采用精确整串匹配。

## What changed and why

Integer division produced zero-length segments for short texts. Compare complete short strings in a separate set and include the remainder of longer inputs in the last segment.

### Verification and compatibility

Verified retained IDs with segment counts 3 and 5, repeated A and ABCDE, and Chinese short texts. Short inputs now use exact whole-string comparison.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · pandas 2.3.3 · local JSONL

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `2 failed in 1.02s` |
| 修复及相关测试 / Fix and related checks | `7 passed, 1 warning in 1.95s` |

从 `doc` 根目录运行以下命令，可复现故障并验证修复。两次运行的测试范围可在[清单](../repro/cases.json)中按 `B23` 核对。

Run from the `doc` checkout to reproduce and verify. Look up `B23` in the [manifest](../repro/cases.json) for the exact tests on each side.

```bash
python docs/bugfixes/repro/with_services.py B23
```

以下为修复分支的 pytest 命令，需先配置上述环境和相应服务。 / The underlying command runs on the fix with the listed environment and services active.

```bash
python -B -m pytest -q -ra --tb=short -p no:cacheprovider test/cpu_only/test_short_ngram.py test/cpu_only/test_dedup_single_input_keys.py
```

## 变更文件 / Changed files

- [`dataflow/operators/general_text/filter/ngramhash_deduplicate_filter.py`](https://github.com/QIW9/DataFlow/blob/cc5df2d91241c31cd707d7023a8d038b78805b77/dataflow/operators/general_text/filter/ngramhash_deduplicate_filter.py)
- [`test/cpu_only/test_short_ngram.py`](https://github.com/QIW9/DataFlow/blob/cc5df2d91241c31cd707d7023a8d038b78805b77/test/cpu_only/test_short_ngram.py)
