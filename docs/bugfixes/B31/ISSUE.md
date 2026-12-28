# B31 · 缺失文本被发送为字面量 nan

**Missing cells are sent to the model as the word nan**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [PR 文稿 / PR draft](PR.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 优先级 / Priority | P1 |
| 复现基线 / Reproduced on | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 环境 / Environment | DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · Qwen2.5-0.5B-Instruct · Transformers 4.57.6 · loopback HTTP |
| 回归用例 / Regression | [`test/cpu_only/test_missing_text.py`](https://github.com/QIW9/DataFlow/blob/96ce7db626205a188ef9d7be7b4e39bd7a01fad7/test/cpu_only/test_missing_text.py) |

## 复现步骤与实际结果

CSV 中留一个空单元格，或让 JSONL 中间行缺少 `raw_content`。首尾放 Hello 和 Bye。生成器多发一次 `nan`，改写器也会发出 `Repeat: nan` 并改变缺值。

### 预期结果

缺值应跳过模型请求并保留原位置。用户实际输入的字符串 `"nan"` 仍应作为文本发送。

## Steps and observed behavior

Between Hello and Bye, leave a blank CSV cell or omit `raw_content` from the middle JSONL record. Generation sends an extra `nan` and refinement sends `Repeat: nan` and changes the missing value.

### Expected behavior

Skip requests for missing values while retaining their positions. An actual user string `"nan"` should still be sent as text.

## 基线复现 / Baseline replay

仅将该分支的新增回归测试复制到临时基线目录，业务代码保持基线版本。请先按[环境说明](../VERIFICATION.md)准备，再从 `doc` 根目录运行。

Copy only the new regression test to a temporary export of the base. The application code stays at the base revision. Prepare the [environment](../VERIFICATION.md) and run from the `doc` checkout.

```bash
python docs/bugfixes/repro/with_services.py B31 --stage base
```

实际失败用例及 pytest 摘要如下。复现脚本核对这些失败项，符合预期时自身返回成功。

The following test IDs failed on the base. The wrapper succeeds when pytest reproduces this failure set.

```text
test/cpu_only/test_missing_text.py::test_missing_cells_are_not_prompts[True-jsonl]
test/cpu_only/test_missing_text.py::test_missing_cells_are_not_prompts[True-csv]
test/cpu_only/test_missing_text.py::test_missing_cells_are_not_prompts[False-jsonl]
test/cpu_only/test_missing_text.py::test_missing_cells_are_not_prompts[False-csv]
4 failed, 1 passed in 30.76s
```
