# B36 · 在单字符超过词元预算时终止分割

**Terminate splitting for indivisible Unicode characters**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b36-token-recursion`](https://github.com/QIW9/DataFlow/tree/fix/b36-token-recursion) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [dc0c782](https://github.com/QIW9/DataFlow/commit/dc0c7824bc265a6ac22a7f4a7e3103916c5082ab) · `dc0c7824bc265a6ac22a7f4a7e3103916c5082ab` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...dc0c7824bc265a6ac22a7f4a7e3103916c5082ab) |

## 修复说明

单字符二分的中点为零，右半段与原文相同。构造时再获取默认分词器，避免导入时固定编码器。加入单字符终止条件，在请求或生成文件前报告 `ValueError`。

### 验证与兼容性

上限 1 时零请求、无结果文件。上限 2 时发出一次包含完整字符的本地请求，重读产物与回复相同，原件未改变。

## What changed and why

Bisecting one character yields a zero midpoint and an unchanged right half. Resolve the default tokenizer at construction time to avoid retaining an import-time encoder. Add a single-character base case that raises `ValueError` before any request or output.

### Verification and compatibility

With limit 1 there was no request or output. Limit 2 sent one local request containing the whole character. The reopened file matched the reply and the source stayed unchanged.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · tiktoken 0.14.0 · cl100k_base · Qwen2.5-0.5B-Instruct

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `2 failed, 1 passed in 15.75s` |
| 修复及相关测试 / Fix and related checks | `22 passed in 16.45s` |

从 `doc` 根目录运行以下命令，可复现故障并验证修复。两次运行的测试范围可在[清单](../repro/cases.json)中按 `B36` 核对。

Run from the `doc` checkout to reproduce and verify. Look up `B36` in the [manifest](../repro/cases.json) for the exact tests on each side.

```bash
python docs/bugfixes/repro/with_services.py B36
```

以下为修复分支的 pytest 命令，需先配置上述环境和相应服务。 / The underlying command runs on the fix with the listed environment and services active.

```bash
python -B -m pytest -q -ra --tb=short -p no:cacheprovider test/cpu_only/test_token_recursion.py test/cpu_only/test_chunked_output_paths.py test/cpu_only/test_chunked_generator_failures.py
```

## 变更文件 / Changed files

- [`dataflow/operators/core_text/generate/chunked_prompted_generator.py`](https://github.com/QIW9/DataFlow/blob/dc0c7824bc265a6ac22a7f4a7e3103916c5082ab/dataflow/operators/core_text/generate/chunked_prompted_generator.py)
- [`test/cpu_only/test_token_recursion.py`](https://github.com/QIW9/DataFlow/blob/dc0c7824bc265a6ac22a7f4a7e3103916c5082ab/test/cpu_only/test_token_recursion.py)
