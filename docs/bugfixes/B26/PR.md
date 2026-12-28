# B26 · 在两种知识分块器中执行最小词元数限制

**Honor minimum token counts in both chunk generators**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b26-minimum-chunk`](https://github.com/QIW9/DataFlow/tree/fix/b26-minimum-chunk) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [965db80](https://github.com/QIW9/DataFlow/commit/965db80d9cc9e7063064ac30f33c493f878ea632) · `965db80d9cc9e7063064ac30f33c493f878ea632` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...965db80d9cc9e7063064ac30f33c493f878ea632) |

## 修复说明

参数被保存却未参与分块。校验下限是 0 到块长之间的整数，按 `chunk.token_count` 过滤。默认值从声明的 100 改为 0，以保留省略参数时原有的不过滤行为。

### 验证与兼容性

分别回读行内结果和外部 JSON，下限 1、2、10 对应块数 1、1、0。显式下限也会丢弃不足的整篇短文和尾块，调用方应核对数据保留要求。

## What changed and why

The parameter was stored but never applied. Validate an integer from zero to the chunk size and filter on `chunk.token_count`. Change the declared default from 100 to 0 to preserve the previous effective behavior when omitted.

### Verification and compatibility

Checked inline output and external JSON. Minimums 1, 2 and 10 yielded 1, 1 and 0 chunks respectively. Explicit thresholds can discard whole short documents and tails. Review retention requirements before enabling one.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · chonkie 1.3.1 · all-MiniLM-L6-v2 tokenizer

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `2 failed, 4 passed in 10.16s` |
| 修复及相关测试 / Fix and related checks | `14 passed in 8.41s` |

从 `doc` 根目录运行以下命令，可复现故障并验证修复。两次运行的测试范围可在[清单](../repro/cases.json)中按 `B26` 核对。

Run from the `doc` checkout to reproduce and verify. Look up `B26` in the [manifest](../repro/cases.json) for the exact tests on each side.

```bash
python docs/bugfixes/repro/with_services.py B26
```

以下为修复分支的 pytest 命令，需先配置上述环境和相应服务。 / The underlying command runs on the fix with the listed environment and services active.

```bash
python -B -m pytest -q -ra --tb=short -p no:cacheprovider test/cpu_only/test_minimum_chunk.py test/cpu_only/test_kbc_chunk_long_document.py
```

## 变更文件 / Changed files

- [`dataflow/operators/knowledge_cleaning/generate/kbc_chunk_generator.py`](https://github.com/QIW9/DataFlow/blob/965db80d9cc9e7063064ac30f33c493f878ea632/dataflow/operators/knowledge_cleaning/generate/kbc_chunk_generator.py)
- [`dataflow/operators/knowledge_cleaning/generate/kbc_chunk_generator_batch.py`](https://github.com/QIW9/DataFlow/blob/965db80d9cc9e7063064ac30f33c493f878ea632/dataflow/operators/knowledge_cleaning/generate/kbc_chunk_generator_batch.py)
- [`test/cpu_only/test_minimum_chunk.py`](https://github.com/QIW9/DataFlow/blob/965db80d9cc9e7063064ac30f33c493f878ea632/test/cpu_only/test_minimum_chunk.py)
