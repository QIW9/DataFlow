# B07 · 全量过滤后，下游报错或继续暴露上轮结果

**Empty stages can fail or leave a previous run's output in place**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [PR 文稿 / PR draft](PR.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 优先级 / Priority | P1 |
| 复现基线 / Reproduced on | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 环境 / Environment | DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · pandas 2.3.3 · NumPy 1.26.4 · local filesystem |
| 回归用例 / Regression | [`test/cpu_only/test_empty_pipeline.py`](https://github.com/QIW9/DataFlow/blob/dd305f6a25d40e10652664555e9b26da975d49b5/test/cpu_only/test_empty_pipeline.py) |

## 复现步骤与实际结果

将四条空答案依次交给 QA 评估、标记过滤、消息转换。第二步无行，第三步报缺列。关闭续跑并预置旧的第三步文件时，分批执行还可能保留旧记录。

### 预期结果

合法空结果应传到末步并落盘，真正缺少必需列的源文件仍应报错。

## Steps and observed behavior

Run QA evaluation, flag filtering and message generation on four empty answers. Stage two emits no rows and the next stage reports missing columns. With resume disabled and a pre-existing final file, batched execution can leave stale rows in place.

### Expected behavior

Propagate an empty result through the final stage and write it to disk. A source missing a required column must still fail.

## 基线复现 / Baseline replay

仅将该分支的新增回归测试复制到临时基线目录，业务代码保持基线版本。请先按[环境说明](../VERIFICATION.md)准备，再从 `doc` 根目录运行。

Copy only the new regression test to a temporary export of the base. The application code stays at the base revision. Prepare the [environment](../VERIFICATION.md) and run from the `doc` checkout.

```bash
python docs/bugfixes/repro/with_services.py B07 --stage base
```

实际失败用例及 pytest 摘要如下。复现脚本核对这些失败项，符合预期时自身返回成功。

The following test IDs failed on the base. The wrapper succeeds when pytest reproduces this failure set.

```text
test/cpu_only/test_empty_pipeline.py::test_empty_stage_is_published_even_on_rerun[False-FileStorage]
test/cpu_only/test_empty_pipeline.py::test_empty_stage_is_published_even_on_rerun[False-BatchedFileStorage]
test/cpu_only/test_empty_pipeline.py::test_empty_stage_is_published_even_on_rerun[False-StreamBatchedFileStorage]
test/cpu_only/test_empty_pipeline.py::test_empty_stage_is_published_even_on_rerun[True-FileStorage]
test/cpu_only/test_empty_pipeline.py::test_empty_stage_is_published_even_on_rerun[True-BatchedFileStorage]
test/cpu_only/test_empty_pipeline.py::test_empty_stage_is_published_even_on_rerun[True-StreamBatchedFileStorage]
6 failed, 1 passed in 1.11s
```
