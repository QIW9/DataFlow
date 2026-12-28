# B30 · 模型请求明确失败，改写步骤仍提交空值并跳过重跑

**Failed model rewrites advance the checkpoint and block a retry**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [PR 文稿 / PR draft](PR.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 优先级 / Priority | P1 |
| 复现基线 / Reproduced on | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 环境 / Environment | DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · Qwen2.5-0.5B-Instruct · Transformers 4.57.6 · loopback HTTP |
| 回归用例 / Regression | [`test/cpu_only/test_refiner_failure.py`](https://github.com/QIW9/DataFlow/blob/654b04f54bad69e98e6c30f003f261265d57a542/test/cpu_only/test_refiner_failure.py) |

## 复现步骤与实际结果

让 `PromptedRefiner` 把 Blue cheese 发往只接受 GET 的本机 `/health`。POST 收到 405，步骤仍把原字段写为 `null` 并提交第 1 步。服务恢复后复用目录，没有新请求。

### 预期结果

失败批不能发布部分结果或推进检查点。服务恢复后应能从原检查点重试并保留源文件。

## Steps and observed behavior

Point `PromptedRefiner` at a local GET-only `/health` endpoint with Blue cheese as input. A POST gets 405, yet the refiner publishes `null` and commits step 1. Resuming after recovery issues no request.

### Expected behavior

A failed batch must publish no partial output or checkpoint progress. Recovery should retry from the original cursor and leave the input intact.

## 基线复现 / Baseline replay

仅将该分支的新增回归测试复制到临时基线目录，业务代码保持基线版本。请先按[环境说明](../VERIFICATION.md)准备，再从 `doc` 根目录运行。

Copy only the new regression test to a temporary export of the base. The application code stays at the base revision. Prepare the [environment](../VERIFICATION.md) and run from the `doc` checkout.

```bash
python docs/bugfixes/repro/with_services.py B30 --stage base
```

实际失败用例及 pytest 摘要如下。复现脚本核对这些失败项，符合预期时自身返回成功。

The following test IDs failed on the base. The wrapper succeeds when pytest reproduces this failure set.

```text
test/cpu_only/test_refiner_failure.py::test_http_failure_keeps_the_batch_retryable[True]
test/cpu_only/test_refiner_failure.py::test_http_failure_keeps_the_batch_retryable[False]
test/cpu_only/test_refiner_failure.py::test_invalid_reply_leaves_a_valid_sibling_unpublished[None]
test/cpu_only/test_refiner_failure.py::test_invalid_reply_leaves_a_valid_sibling_unpublished[]
test/cpu_only/test_refiner_failure.py::test_invalid_reply_leaves_a_valid_sibling_unpublished[  ]
5 failed in 16.02s
```
