# B25 · 句数过滤器漏识别中文句末标点

**Chinese sentence endings are missing from the sentence counter**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [PR 文稿 / PR draft](PR.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 优先级 / Priority | P1 |
| 复现基线 / Reproduced on | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 环境 / Environment | DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · pandas 2.3.3 · local JSONL |
| 回归用例 / Regression | [`test/cpu_only/test_sentence_endings.py`](https://github.com/QIW9/DataFlow/blob/47729dbf54ab3d10b7f7532181a9e35df98d5721/test/cpu_only/test_sentence_endings.py) |

## 复现步骤与实际结果

将 `甲。乙！丙？`、`甲.乙!丙?` 和 `One. Two! Three?` 交给三句阈值过滤器。第一条被删除，其余两条通过。

### 预期结果

三种句末标点写法都应计为三句，单句和只有两段非空内容的文本仍应被过滤。

## Steps and observed behavior

Apply a three-sentence threshold to `甲。乙！丙？`, `甲.乙!丙?` and `One. Two! Three?`. Only the first record is lost.

### Expected behavior

Count all three variants as three sentences. Reject single sentences and examples with only two nonempty segments.

## 基线复现 / Baseline replay

仅将该分支的新增回归测试复制到临时基线目录，业务代码保持基线版本。请先按[环境说明](../VERIFICATION.md)准备，再从 `doc` 根目录运行。

Copy only the new regression test to a temporary export of the base. The application code stays at the base revision. Prepare the [environment](../VERIFICATION.md) and run from the `doc` checkout.

```bash
python docs/bugfixes/repro/with_services.py B25 --stage base
```

实际失败用例及 pytest 摘要如下。复现脚本核对这些失败项，符合预期时自身返回成功。

The following test IDs failed on the base. The wrapper succeeds when pytest reproduces this failure set.

```text
test/cpu_only/test_sentence_endings.py::test_sentence_threshold_treats_cjk_and_ascii_endings_equally
1 failed in 3.12s
```
