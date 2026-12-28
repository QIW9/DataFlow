# B21 · 推理类别统计遇到内置分类即报错

**Built-in reasoning categories raise a string-index TypeError**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [PR 文稿 / PR draft](PR.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 优先级 / Priority | P2 |
| 复现基线 / Reproduced on | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 环境 / Environment | DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · pandas 2.3.3 · local JSONL |
| 回归用例 / Regression | [`test/cpu_only/test_category_counts.py`](https://github.com/QIW9/DataFlow/blob/2c1de9fef06c42283cd3044bebf9ad547b585732/test/cpu_only/test_category_counts.py) |

## 复现步骤与实际结果

输入两条代数与数论一级分类、线性代数与群论二级分类的样本，再加一条一级为算术的样本。调用 `ReasoningCategoryDatasetEvaluator.run` 即报 `list indices must be integers or slices, not str`。

### 预期结果

返回按一级分类组织的映射，各二级计数只归属于对应一级分类。

## Steps and observed behavior

Provide two Algebra and Number Theory samples with Linear Algebra and Group Theory as their topic, plus one Arithmetic sample. `ReasoningCategoryDatasetEvaluator.run` raises `list indices must be integers or slices, not str`.

### Expected behavior

Return a mapping keyed by the primary category and count each secondary topic within its own primary category.

## 基线复现 / Baseline replay

仅将该分支的新增回归测试复制到临时基线目录，业务代码保持基线版本。请先按[环境说明](../VERIFICATION.md)准备，再从 `doc` 根目录运行。

Copy only the new regression test to a temporary export of the base. The application code stays at the base revision. Prepare the [environment](../VERIFICATION.md) and run from the `doc` checkout.

```bash
python docs/bugfixes/repro/with_services.py B21 --stage base
```

实际失败用例及 pytest 摘要如下。复现脚本核对这些失败项，符合预期时自身返回成功。

The following test IDs failed on the base. The wrapper succeeds when pytest reproduces this failure set.

```text
test/cpu_only/test_category_counts.py::test_category_counts_are_scoped_to_each_primary[keys0]
test/cpu_only/test_category_counts.py::test_category_counts_are_scoped_to_each_primary[keys1]
2 failed in 1.05s
```
