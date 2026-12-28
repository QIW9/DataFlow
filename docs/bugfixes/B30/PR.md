# B30 · 在提交改写批次前拒绝无效模型回复

**Reject failed model replies before committing a batch**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b30-refiner-failure`](https://github.com/QIW9/DataFlow/tree/fix/b30-refiner-failure) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [654b04f](https://github.com/QIW9/DataFlow/commit/654b04f54bad69e98e6c30f003f261265d57a542) · `654b04f54bad69e98e6c30f003f261265d57a542` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...654b04f54bad69e98e6c30f003f261265d57a542) |

## 修复说明

旧逻辑只看返回数量，同长度的失败占位值也能提交。透传服务异常，检查返回容器和每条响应，在写入前拒绝非字符串、空串或全空白响应。

### 验证与兼容性

实测 405 及同一地址停机再恢复。关闭记录、开启记录和显式检查点三组均在失败时停留第 0 步，恢复后各发两次请求并提交第 1 步。整批重试可能重复请求已成功的兄弟记录。

## What changed and why

Length checks allowed failure placeholders to pass. Propagate serving exceptions, validate the batch container and reject non-string, empty or whitespace-only replies before writing.

### Verification and compatibility

Exercised 405 and an outage followed by recovery at the same address. With recording off, recording on or explicit checkpoints, failure left step 0 and recovery issued two requests and committed step 1. Batch retries can repeat calls for successful siblings.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · Qwen2.5-0.5B-Instruct · Transformers 4.57.6 · loopback HTTP

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `5 failed in 16.02s` |
| 修复及相关测试 / Fix and related checks | `49 passed in 21.64s` |

从 `doc` 根目录运行以下命令，可复现故障并验证修复。两次运行的测试范围可在[清单](../repro/cases.json)中按 `B30` 核对。

Run from the `doc` checkout to reproduce and verify. Look up `B30` in the [manifest](../repro/cases.json) for the exact tests on each side.

```bash
python docs/bugfixes/repro/with_services.py B30
```

以下为修复分支的 pytest 命令，需先配置上述环境和相应服务。 / The underlying command runs on the fix with the listed environment and services active.

```bash
python -B -m pytest -q -ra --tb=short -p no:cacheprovider test/cpu_only/test_refiner_failure.py test/cpu_only/test_core_text_empty_row_alignment.py test/cpu_only/test_prompted_generator_failure_propagation.py test/cpu_only/test_pipeline_enhanced_checkpoint.py
```

## 变更文件 / Changed files

- [`dataflow/operators/core_text/refine/prompted_refiner.py`](https://github.com/QIW9/DataFlow/blob/654b04f54bad69e98e6c30f003f261265d57a542/dataflow/operators/core_text/refine/prompted_refiner.py)
- [`test/cpu_only/test_refiner_failure.py`](https://github.com/QIW9/DataFlow/blob/654b04f54bad69e98e6c30f003f261265d57a542/test/cpu_only/test_refiner_failure.py)
