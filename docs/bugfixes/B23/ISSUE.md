# B23 · 默认分段去重将不同短文本全部视作相同

**Segmented deduplication collapses distinct short documents**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [PR 文稿 / PR draft](PR.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 优先级 / Priority | P1 |
| 复现基线 / Reproduced on | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 环境 / Environment | DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · pandas 2.3.3 · local JSONL |
| 回归用例 / Regression | [`test/cpu_only/test_short_ngram.py`](https://github.com/QIW9/DataFlow/blob/cc5df2d91241c31cd707d7023a8d038b78805b77/test/cpu_only/test_short_ngram.py) |

## 复现步骤与实际结果

按顺序输入好、坏、红、绿、A、AB、CD、好。默认 `n_gram=3` 的 `NgramHashDeduplicateFilter` 只保留第一条。

### 预期结果

保留前七种不同文本及原始顺序，只去掉重复的最后一条。

## Steps and observed behavior

Send 好, 坏, 红, 绿, A, AB, CD and 好 in that order to `NgramHashDeduplicateFilter` with its default `n_gram=3`. Only the first survives.

### Expected behavior

Retain the seven distinct texts in input order and remove the repeated final value.

## 基线复现 / Baseline replay

仅将该分支的新增回归测试复制到临时基线目录，业务代码保持基线版本。请先按[环境说明](../VERIFICATION.md)准备，再从 `doc` 根目录运行。

Copy only the new regression test to a temporary export of the base. The application code stays at the base revision. Prepare the [environment](../VERIFICATION.md) and run from the `doc` checkout.

```bash
python docs/bugfixes/repro/with_services.py B23 --stage base
```

实际失败用例及 pytest 摘要如下。复现脚本核对这些失败项，符合预期时自身返回成功。

The following test IDs failed on the base. The wrapper succeeds when pytest reproduces this failure set.

```text
test/cpu_only/test_short_ngram.py::test_short_texts_use_whole_values[3]
test/cpu_only/test_short_ngram.py::test_short_texts_use_whole_values[5]
2 failed in 1.02s
```
