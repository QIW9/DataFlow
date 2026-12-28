# B32 · 读取错误文件与成功结果同名时，坏行证据被覆盖

**Generation exports can overwrite the JSONL error ledger**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [PR 文稿 / PR draft](PR.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 优先级 / Priority | P1 |
| 复现基线 / Reproduced on | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 环境 / Environment | DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · Qwen2.5-0.5B-Instruct · Transformers 4.57.6 · loopback HTTP |
| 回归用例 / Regression | [`test/cpu_only/test_error_ledger.py`](https://github.com/QIW9/DataFlow/blob/a2e64cbeafd3daccdc74fb82d5c0c1e7b73ccde3/test/cpu_only/test_error_ledger.py) |

## 复现步骤与实际结果

在两条有效记录中插入坏行 `broken`。将 `JSONLReadPolicy.errors_path` 和 `RecordedGenerationRunner` 的成功输出设为同一路径。读取报告拒绝一行，但落盘文件只剩两条成功回复。

### 预期结果

在发送模型请求或改动文件前拒绝冲突。独立的错误文件应保留第 2 行的位置。

## Steps and observed behavior

Insert `broken` between two valid records. Use one path for `JSONLReadPolicy.errors_path` and the success export of `RecordedGenerationRunner`. The report counts one rejection, but only the two successful replies remain on disk.

### Expected behavior

Reject conflicting paths before making requests or modifying files. A distinct ledger must preserve the location of line 2.

## 基线复现 / Baseline replay

仅将该分支的新增回归测试复制到临时基线目录，业务代码保持基线版本。请先按[环境说明](../VERIFICATION.md)准备，再从 `doc` 根目录运行。

Copy only the new regression test to a temporary export of the base. The application code stays at the base revision. Prepare the [environment](../VERIFICATION.md) and run from the `doc` checkout.

```bash
python docs/bugfixes/repro/with_services.py B32 --stage base
```

实际失败用例及 pytest 摘要如下。复现脚本核对这些失败项，符合预期时自身返回成功。

The following test IDs failed on the base. The wrapper succeeds when pytest reproduces this failure set.

```text
test/cpu_only/test_error_ledger.py::test_ledger_path_conflicts_precede_all_side_effects[result]
test/cpu_only/test_error_ledger.py::test_ledger_path_conflicts_precede_all_side_effects[outcomes]
test/cpu_only/test_error_ledger.py::test_ledger_path_conflicts_precede_all_side_effects[state]
test/cpu_only/test_error_ledger.py::test_ledger_path_conflicts_precede_all_side_effects[link]
test/cpu_only/test_error_ledger.py::test_ledger_path_conflicts_precede_all_side_effects[hardlink]
5 failed, 1 passed in 26.79s
```
