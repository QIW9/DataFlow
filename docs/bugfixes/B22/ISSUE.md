# B22 · 推理答案比对不能处理非连续整数索引

**Exact reasoning comparison fails on irregular integer indexes**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [PR 文稿 / PR draft](PR.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 优先级 / Priority | P2 |
| 复现基线 / Reproduced on | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 环境 / Environment | DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · PyArrow 20.0.0 · pandas 2.3.3 · Parquet |
| 回归用例 / Regression | [`test/cpu_only/test_truth_index.py`](https://github.com/QIW9/DataFlow/blob/d2525cf454301a1f6fe6b6b866d062a7f97b5882/test/cpu_only/test_truth_index.py) |

## 复现步骤与实际结果

两条生成答案都是 `\boxed{2}`，标准答案分别为 1、2。用 `compare_method="exact"` 处理索引为 `[21,34]` 的 Parquet，报 `KeyError: 0`。

### 预期结果

每个生成答案应与同一行的标准答案比较，只有 ID 2 被保留。

## Steps and observed behavior

Store two generated `\boxed{2}` answers with references 1 and 2 in Parquet indexed by `[21,34]`. Running `compare_method="exact"` raises `KeyError: 0`.

### Expected behavior

Compare each answer with the reference in the same row and keep only ID 2.

## 基线复现 / Baseline replay

仅将该分支的新增回归测试复制到临时基线目录，业务代码保持基线版本。请先按[环境说明](../VERIFICATION.md)准备，再从 `doc` 根目录运行。

Copy only the new regression test to a temporary export of the base. The application code stays at the base revision. Prepare the [environment](../VERIFICATION.md) and run from the `doc` checkout.

```bash
python docs/bugfixes/repro/with_services.py B22 --stage base
```

实际失败用例及 pytest 摘要如下。复现脚本核对这些失败项，符合预期时自身返回成功。

The following test IDs failed on the base. The wrapper succeeds when pytest reproduces this failure set.

```text
test/cpu_only/test_truth_index.py::test_compare_answers_on_the_same_row[index1]
test/cpu_only/test_truth_index.py::test_compare_answers_on_the_same_row[index2]
test/cpu_only/test_truth_index.py::test_compare_answers_on_the_same_row[index3]
3 failed, 1 passed, 2 warnings in 2.65s
```
