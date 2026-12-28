# B54 · 提示词测试的四种参数组合缺少必需参数

**Four prompt restriction cases omit a required argument**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [PR 文稿 / PR draft](PR.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 优先级 / Priority | P3 |
| 复现基线 / Reproduced on | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 环境 / Environment | DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · pytest 9.2.0 · cpu or api |
| 回归用例 / Regression | [`test/cpu_only/test_prompt_restrict.py`](https://github.com/QIW9/DataFlow/blob/236bd5a97dc36797ce9fb34c6336cebb697602bf/test/cpu_only/test_prompt_restrict.py) |

## 复现步骤与实际结果

直接运行 `test_prompt_restrict.py`。四组允许的模板值以关键字构造 `OpMiddle` 时漏传必需参数 `x`，抛出与模板无关的类型错误。原标记选择还会漏掉该模块中 43 个未标记的用例。

### 预期结果

合法参数应成功，非法模板应因模板类型被拒绝，CPU 测试选择应包含这些用例。

## Steps and observed behavior

Run `test_prompt_restrict.py` directly. Four valid keyword cases construct `OpMiddle` without its required `x` and raise an unrelated type error. The marker-based selection also missed 43 unmarked cases in this module.

### Expected behavior

Valid inputs should pass, invalid prompts should fail for the expected type reason, and the CPU selection should collect these cases.

## 基线复现 / Baseline replay

两边均运行各自版本的原测试及三份相关文件。请先按[环境说明](../VERIFICATION.md)准备，再从 `doc` 根目录运行。

Each revision runs its own prompt tests alongside three related files. Prepare the [environment](../VERIFICATION.md) and run from the `doc` checkout.

```bash
python docs/bugfixes/repro/with_services.py B54 --stage base
```

实际失败用例及 pytest 摘要如下。复现脚本核对这些失败项，符合预期时自身返回成功。

The following test IDs failed on the base. The wrapper succeeds when pytest reproduces this failure set.

```text
test/cpu_only/test_prompt_restrict.py::test_allowed_values_positional_and_keyword[value0-OpMiddle]
test/cpu_only/test_prompt_restrict.py::test_allowed_values_positional_and_keyword[value1-OpMiddle]
test/cpu_only/test_prompt_restrict.py::test_allowed_values_positional_and_keyword[value2-OpMiddle]
test/cpu_only/test_prompt_restrict.py::test_allowed_values_positional_and_keyword[None-OpMiddle]
4 failed, 55 passed in 1.04s
```
