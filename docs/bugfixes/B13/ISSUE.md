# B13 · Parquet 回读后，多轮对话、ShareGPT 和 Alpaca 历史被误拒

**Parquet list cells fail conversation validation**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [PR 文稿 / PR draft](PR.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 优先级 / Priority | P1 |
| 复现基线 / Reproduced on | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 环境 / Environment | DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · PyArrow 20.0.0 · pandas 2.3.3 · Parquet |
| 回归用例 / Regression | [`test/cpu_only/test_parquet_lists.py`](https://github.com/QIW9/DataFlow/blob/a74cbbca4b9bafe99e149b072ddaadc0b3029a52/test/cpu_only/test_parquet_lists.py) |

## 复现步骤与实际结果

将含 `messages`、ShareGPT `conversations` 或 Alpaca `history` 的记录写入 Parquet 再校验。嵌套列表读回为 NumPy 数组，结构有效的对话也被拒绝。

### 预期结果

应保持消息顺序和内容，结构有效的样本通过校验，非法样本仍被过滤。

## Steps and observed behavior

Round-trip `messages`, ShareGPT `conversations` or Alpaca `history` through Parquet and run the validators. Nested lists arrive as NumPy arrays, so otherwise valid conversations are rejected.

### Expected behavior

Keep message order and content. Accept valid conversations and continue to filter malformed records.

## 基线复现 / Baseline replay

仅将该分支的新增回归测试复制到临时基线目录，业务代码保持基线版本。请先按[环境说明](../VERIFICATION.md)准备，再从 `doc` 根目录运行。

Copy only the new regression test to a temporary export of the base. The application code stays at the base revision. Prepare the [environment](../VERIFICATION.md) and run from the `doc` checkout.

```bash
python docs/bugfixes/repro/with_services.py B13 --stage base
```

实际失败用例及 pytest 摘要如下。复现脚本核对这些失败项，符合预期时自身返回成功。

The following test IDs failed on the base. The wrapper succeeds when pytest reproduces this failure set.

```text
test/cpu_only/test_parquet_lists.py::test_list_cells_reach_the_actual_validator[messages-FileStorage]
test/cpu_only/test_parquet_lists.py::test_list_cells_reach_the_actual_validator[messages-LazyFileStorage]
test/cpu_only/test_parquet_lists.py::test_list_cells_reach_the_actual_validator[conversations-FileStorage]
test/cpu_only/test_parquet_lists.py::test_list_cells_reach_the_actual_validator[conversations-LazyFileStorage]
test/cpu_only/test_parquet_lists.py::test_list_cells_reach_the_actual_validator[history-FileStorage]
test/cpu_only/test_parquet_lists.py::test_list_cells_reach_the_actual_validator[history-LazyFileStorage]
6 failed in 1.05s
```
