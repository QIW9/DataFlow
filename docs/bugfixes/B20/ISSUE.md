# B20 · 数学答案格式过滤器放行所有样本

**The reasoning answer format filter accepts malformed answers**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [PR 文稿 / PR draft](PR.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 优先级 / Priority | P1 |
| 复现基线 / Reproduced on | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 环境 / Environment | DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · PyArrow 20.0.0 · pandas 2.3.3 · Parquet |
| 回归用例 / Regression | [`test/cpu_only/test_boxed_answer.py`](https://github.com/QIW9/DataFlow/blob/19a71b7ee9774e84e495211d7f45c0f520c1da1f/test/cpu_only/test_boxed_answer.py) |

## 复现步骤与实际结果

向 `ReasoningAnswerFormatterFilter` 同时输入 `\boxed{2}`、裸数字、空串、未闭合标记、空值和普通句子。原实现将正反例全部保留。

### 预期结果

只保留最后一个 `\boxed` 标记内有非空内容且花括号配平的答案，支持嵌套公式和转义括号。

## Steps and observed behavior

Feed `ReasoningAnswerFormatterFilter` a valid `\boxed{2}`, a bare number, an empty string, an unclosed marker, a null and ordinary prose. The original filter keeps every example.

### Expected behavior

Keep answers whose last `\boxed` marker has balanced braces and nonblank content. Support nested expressions and escaped braces.

## 基线复现 / Baseline replay

仅将该分支的新增回归测试复制到临时基线目录，业务代码保持基线版本。请先按[环境说明](../VERIFICATION.md)准备，再从 `doc` 根目录运行。

Copy only the new regression test to a temporary export of the base. The application code stays at the base revision. Prepare the [environment](../VERIFICATION.md) and run from the `doc` checkout.

```bash
python docs/bugfixes/repro/with_services.py B20 --stage base
```

实际失败用例及 pytest 摘要如下。复现脚本核对这些失败项，符合预期时自身返回成功。

The following test IDs failed on the base. The wrapper succeeds when pytest reproduces this failure set.

```text
test/cpu_only/test_boxed_answer.py::test_keep_only_well_formed_boxed_answers[None]
test/cpu_only/test_boxed_answer.py::test_keep_only_well_formed_boxed_answers[index1]
2 failed in 1.20s
```
