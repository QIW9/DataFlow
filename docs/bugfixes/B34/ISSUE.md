# B34 · 模板缺字段策略失效，变量内容会被二次替换

**Template rendering misses absent fields and expands inserted text twice**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [PR 文稿 / PR draft](PR.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 优先级 / Priority | P1 |
| 复现基线 / Reproduced on | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 环境 / Environment | DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · Qwen2.5-0.5B-Instruct · Transformers 4.57.6 · loopback HTTP |
| 回归用例 / Regression | [`test/cpu_only/test_single_pass_template.py`](https://github.com/QIW9/DataFlow/blob/6a4f3c6186db10952ada2b3e6001833be41d6a2f/test/cpu_only/test_single_pass_template.py) |

## 复现步骤与实际结果

模板 `Title {a}. Body {b}` 只绑定 a。两种缺字段策略都把 `{b}` 原样发出。若 a 的值本身含 `{b}`，后续替换还会改变已插入的内容。

### 预期结果

`raise` 应在请求前报错，`empty` 应填空。变量值应按字面量插入一次。

## Steps and observed behavior

Bind only a in `Title {a}. Body {b}`. Both missing-field policies send `{b}` literally. A value that itself contains `{b}` can also be rewritten by a subsequent substitution.

### Expected behavior

`raise` must fail before sending and `empty` must insert an empty string. Insert each supplied value literally in one pass.

## 基线复现 / Baseline replay

仅将该分支的新增回归测试复制到临时基线目录，业务代码保持基线版本。请先按[环境说明](../VERIFICATION.md)准备，再从 `doc` 根目录运行。

Copy only the new regression test to a temporary export of the base. The application code stays at the base revision. Prepare the [environment](../VERIFICATION.md) and run from the `doc` checkout.

```bash
python docs/bugfixes/repro/with_services.py B34 --stage base
```

实际失败用例及 pytest 摘要如下。复现脚本核对这些失败项，符合预期时自身返回成功。

The following test IDs failed on the base. The wrapper succeeds when pytest reproduces this failure set.

```text
test/cpu_only/test_single_pass_template.py::test_unbound_placeholder_is_checked_before_serving[False-raise]
test/cpu_only/test_single_pass_template.py::test_unbound_placeholder_is_checked_before_serving[False-empty]
test/cpu_only/test_single_pass_template.py::test_unbound_placeholder_is_checked_before_serving[True-empty]
test/cpu_only/test_single_pass_template.py::test_inserted_values_are_not_reparsed
4 failed, 2 passed in 18.12s
```
