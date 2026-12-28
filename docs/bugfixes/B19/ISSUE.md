# B19 · 普通列布局下，代码长度检查忽略 language

**Flat code records ignore the language-specific length limit**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [PR 文稿 / PR draft](PR.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 优先级 / Priority | P1 |
| 复现基线 / Reproduced on | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 环境 / Environment | DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · pandas 2.3.3 · local JSONL |
| 回归用例 / Regression | [`test/cpu_only/test_code_language.py`](https://github.com/QIW9/DataFlow/blob/11f96ac28336a096b32cf80802c24b5c31096d81/test/cpu_only/test_code_language.py) |

## 复现步骤与实际结果

Python 和 HTML 各有一行 1,101 字符，`language` 与 `lines` 为同级列。两条都得 0 分，过滤器全删。相同数据放在嵌套字典里时 HTML 得 1 分。

### 预期结果

普通列、自定义内容列和嵌套布局应按相同的语言规则评分，保留 HTML。

## Steps and observed behavior

Use one 1,101-character line each for Python and HTML, with `language` alongside `lines`. Both score zero and are filtered out. The same HTML in a nested mapping scores one.

### Expected behavior

Flat, custom-key and nested inputs must apply the same language rules and keep HTML.

## 基线复现 / Baseline replay

仅将该分支的新增回归测试复制到临时基线目录，业务代码保持基线版本。请先按[环境说明](../VERIFICATION.md)准备，再从 `doc` 根目录运行。

Copy only the new regression test to a temporary export of the base. The application code stays at the base revision. Prepare the [environment](../VERIFICATION.md) and run from the `doc` checkout.

```bash
python docs/bugfixes/repro/with_services.py B19 --stage base
```

实际失败用例及 pytest 摘要如下。复现脚本核对这些失败项，符合预期时自身返回成功。

The following test IDs failed on the base. The wrapper succeeds when pytest reproduces this failure set.

```text
test/cpu_only/test_code_language.py::test_language_controls_length_thresholds[lines]
test/cpu_only/test_code_language.py::test_language_controls_length_thresholds[custom]
2 failed, 1 passed in 1.12s
```
