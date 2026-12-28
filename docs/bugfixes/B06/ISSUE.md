# B06 · BatchWrapper 会恢复已过滤掉的行

**BatchWrapper restores filtered rows and leaks columns into later batches**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [PR 文稿 / PR draft](PR.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 优先级 / Priority | P0 |
| 复现基线 / Reproduced on | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 环境 / Environment | DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · pandas 2.3.3 · NumPy 1.26.4 · local filesystem |
| 回归用例 / Regression | [`test/cpu_only/test_batch_wrapper.py`](https://github.com/QIW9/DataFlow/blob/a0512ae7471e9e511363d34f9010650b845af553/test/cpu_only/test_batch_wrapper.py) |

## 复现步骤与实际结果

将 ID 1–5 的记录交给 `ValidationFlagFilter`，仅奇数行有效，`BatchWrapper` 每批 2 条。最终文件仍有五条。换 QA 评估器后，第二批报告输出字段已存在。启用和关闭批缓存都能复现。

### 预期结果

最终文件应只保留 1、3、5。新增评估列应独立生成并对应各自输入行。错误详情应保留全局行号，使用 JSONL 读取策略时还应指向原文件物理行。

## Steps and observed behavior

Wrap `ValidationFlagFilter` with batches of two for IDs 1–5, keeping odd IDs only. All five survive in the final file. With a QA evaluator the next batch reports an existing output column. Both cache settings reproduce the problem.

### Expected behavior

The final file should contain IDs 1, 3 and 5 only. The evaluator should preserve each row and report its global number, along with its physical source line when the JSONL read policy is enabled.

## 基线复现 / Baseline replay

仅将该分支的新增回归测试复制到临时基线目录，业务代码保持基线版本。请先按[环境说明](../VERIFICATION.md)准备，再从 `doc` 根目录运行。

Copy only the new regression test to a temporary export of the base. The application code stays at the base revision. Prepare the [environment](../VERIFICATION.md) and run from the `doc` checkout.

```bash
python docs/bugfixes/repro/with_services.py B06 --stage base
```

实际失败用例及 pytest 摘要如下。复现脚本核对这些失败项，符合预期时自身返回成功。

The following test IDs failed on the base. The wrapper succeeds when pytest reproduces this failure set.

```text
test/cpu_only/test_batch_wrapper.py::test_wrapped_outputs_equal_direct_outputs[False-False]
test/cpu_only/test_batch_wrapper.py::test_wrapped_outputs_equal_direct_outputs[False-True]
test/cpu_only/test_batch_wrapper.py::test_wrapped_outputs_equal_direct_outputs[True-False]
test/cpu_only/test_batch_wrapper.py::test_wrapped_outputs_equal_direct_outputs[True-True]
test/cpu_only/test_batch_wrapper.py::test_evaluation_preserves_source_locations_inside_outer_batches[False]
test/cpu_only/test_batch_wrapper.py::test_evaluation_preserves_source_locations_inside_outer_batches[True]
6 failed in 1.02s
```
