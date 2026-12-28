# B08 · 缺一个字段会使流式 QA 的结果取决于批大小

**Sparse QA results depend on streaming batch size**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [PR 文稿 / PR draft](PR.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 优先级 / Priority | P1 |
| 复现基线 / Reproduced on | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 环境 / Environment | DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · pandas 2.3.3 · NumPy 1.26.4 · local filesystem |
| 回归用例 / Regression | [`test/cpu_only/test_sparse_qa.py`](https://github.com/QIW9/DataFlow/blob/5531df68d0b3fbceb79791bb4e154bab652691b9/test/cpu_only/test_sparse_qa.py) |

## 复现步骤与实际结果

三条 QA 中仅一条省略 `answer`。流式每批一条时，缺值所在批或第一行的列推断使任务失败。一次读取三条时可以保留另外两条。

### 预期结果

同一数据集改变批大小或缺值所在位置，只应剔除缺值行，保留其余行的原始顺序。

## Steps and observed behavior

Omit `answer` from one of three QA records. With a streaming batch size of one, schema inference on the affected batch or the first row can stop the job. Reading all three together keeps the other two.

### Expected behavior

Across batch sizes and missing-value positions, reject just the incomplete row and preserve the order of the others.

## 基线复现 / Baseline replay

仅将该分支的新增回归测试复制到临时基线目录，业务代码保持基线版本。请先按[环境说明](../VERIFICATION.md)准备，再从 `doc` 根目录运行。

Copy only the new regression test to a temporary export of the base. The application code stays at the base revision. Prepare the [environment](../VERIFICATION.md) and run from the `doc` checkout.

```bash
python docs/bugfixes/repro/with_services.py B08 --stage base
```

实际失败用例及 pytest 摘要如下。复现脚本核对这些失败项，符合预期时自身返回成功。

The following test IDs failed on the base. The wrapper succeeds when pytest reproduces this failure set.

```text
test/cpu_only/test_sparse_qa.py::test_missing_value_is_local_to_one_record[1-0]
test/cpu_only/test_sparse_qa.py::test_missing_value_is_local_to_one_record[1-1]
test/cpu_only/test_sparse_qa.py::test_missing_value_is_local_to_one_record[1-2]
test/cpu_only/test_sparse_qa.py::test_missing_value_is_local_to_one_record[3-0]
test/cpu_only/test_sparse_qa.py::test_sparse_numeric_json_keys_stay_strings
5 failed, 2 passed in 1.18s
```
