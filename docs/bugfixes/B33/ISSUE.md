# B33 · 自定义评分范围被内置 1 至 5 解析器截断

**Custom score intervals lose integer replies outside 1–5**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [PR 文稿 / PR draft](PR.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 优先级 / Priority | P1 |
| 复现基线 / Reproduced on | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 环境 / Environment | DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · Qwen2.5-0.5B-Instruct · Transformers 4.57.6 · loopback HTTP |
| 回归用例 / Regression | [`test/cpu_only/test_rating_domain.py`](https://github.com/QIW9/DataFlow/blob/b1cdae081326b942747ebac691d126d63fdfd037/test/cpu_only/test_rating_domain.py) |

## 复现步骤与实际结果

设置过滤区间 `[6,10]`，提示要求输出 8。本机模型实际回复 7，评估器却记为 0，过滤结果为空。默认区间内的 4 分对照正常。

### 预期结果

取模型的实际整数分数并应用配置的闭区间。无法解析的回复不能当成有效的零分。

## Steps and observed behavior

Set the filter to `[6,10]` and request an 8. The local model actually replies 7, which the evaluator records as 0 and drops. A control score of 4 works in the default range.

### Expected behavior

Use the actual integer reply and apply the configured inclusive interval. An invalid reply must be distinct from a real zero.

## 基线复现 / Baseline replay

仅将该分支的新增回归测试复制到临时基线目录，业务代码保持基线版本。请先按[环境说明](../VERIFICATION.md)准备，再从 `doc` 根目录运行。

Copy only the new regression test to a temporary export of the base. The application code stays at the base revision. Prepare the [environment](../VERIFICATION.md) and run from the `doc` checkout.

```bash
python docs/bugfixes/repro/with_services.py B33 --stage base
```

实际失败用例及 pytest 摘要如下。复现脚本核对这些失败项，符合预期时自身返回成功。

The following test IDs failed on the base. The wrapper succeeds when pytest reproduces this failure set.

```text
test/cpu_only/test_rating_domain.py::test_filter_uses_actual_model_reply[8-6-10]
test/cpu_only/test_rating_domain.py::test_invalid_reply_is_not_a_zero
2 failed, 1 passed in 14.76s
```
