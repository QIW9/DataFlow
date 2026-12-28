# B14 · Ray 并行评估丢掉源位置，错误全部指向局部第 2 行

**Ray validation reports worker-local rows and loses source positions**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [PR 文稿 / PR draft](PR.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 优先级 / Priority | P1 |
| 复现基线 / Reproduced on | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 环境 / Environment | DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · Ray 2.61.0 · RayOrch 0.1.2 · 2 replicas |
| 回归用例 / Regression | [`test/cpu_only/test_ray_source_location.py`](https://github.com/QIW9/DataFlow/blob/6d032a48c1a7b9e6da43a50566f79d51ec5a40f1/test/cpu_only/test_ray_source_location.py) |

## 复现步骤与实际结果

八条 QA 的偶数 ID 为空答案，物理第 3 行另插入坏 JSON。启用读取策略，外层每批 4 条，两个 Ray 副本各组 2 条。四个错误都指向第 2 行，无法对应源文件。

### 预期结果

错误应标明逻辑行 2、4、6、8 及物理行 2、5、7、9，输出顺序应与原有效记录相同。

## Steps and observed behavior

Use eight QA records with empty answers on even IDs and an invalid JSON line at physical line 3. Enable the read policy, outer batches of four, two Ray replicas and groups of two. All four errors report row 2 and lose their source positions.

### Expected behavior

Report logical rows 2, 4, 6 and 8 and physical lines 2, 5, 7 and 9. Preserve the input order of valid JSON records.

## 基线复现 / Baseline replay

仅将该分支的新增回归测试复制到临时基线目录，业务代码保持基线版本。请先按[环境说明](../VERIFICATION.md)准备，再从 `doc` 根目录运行。

Copy only the new regression test to a temporary export of the base. The application code stays at the base revision. Prepare the [environment](../VERIFICATION.md) and run from the `doc` checkout.

```bash
python docs/bugfixes/repro/with_services.py B14 --stage base
```

实际失败用例及 pytest 摘要如下。复现脚本核对这些失败项，符合预期时自身返回成功。

The following test IDs failed on the base. The wrapper succeeds when pytest reproduces this failure set.

```text
test/cpu_only/test_ray_source_location.py::test_ray_reports_logical_and_physical_rows_across_batches
1 failed in 8.36s
```
