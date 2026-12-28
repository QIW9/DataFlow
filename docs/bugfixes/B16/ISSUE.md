# B16 · 编译时漏检列表形式的输入键

**Compilation overlooks missing columns in input key lists**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [PR 文稿 / PR draft](PR.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 优先级 / Priority | P2 |
| 复现基线 / Reproduced on | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 环境 / Environment | DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · pandas 2.3.3 · local JSONL |
| 回归用例 / Regression | [`test/cpu_only/test_list_input_keys.py`](https://github.com/QIW9/DataFlow/blob/d6707c7dd22e4813aff87c0dcd15cb221cb30295/test/cpu_only/test_list_input_keys.py) |

## 复现步骤与实际结果

先转小写，再运行 `HashDeduplicateFilter(input_keys=["text", "absent"])`。缺列在编译时通过，第一步落盘后才报 `KeyError`。

### 预期结果

编译时就应指出缺失的 `absent`，不应留下部分产物。有效字段列表应能运行。

## Steps and observed behavior

Run a lowercase step followed by `HashDeduplicateFilter(input_keys=["text", "absent"])`. Compilation accepts the missing field. Execution fails with `KeyError` after step one has written output.

### Expected behavior

Compilation should identify `absent` before any partial output. A valid list of columns should run successfully.

## 基线复现 / Baseline replay

仅将该分支的新增回归测试复制到临时基线目录，业务代码保持基线版本。请先按[环境说明](../VERIFICATION.md)准备，再从 `doc` 根目录运行。

Copy only the new regression test to a temporary export of the base. The application code stays at the base revision. Prepare the [environment](../VERIFICATION.md) and run from the `doc` checkout.

```bash
python docs/bugfixes/repro/with_services.py B16 --stage base
```

实际失败用例及 pytest 摘要如下。复现脚本核对这些失败项，符合预期时自身返回成功。

The following test IDs failed on the base. The wrapper succeeds when pytest reproduces this failure set.

```text
test/cpu_only/test_list_input_keys.py::test_list_keys_checked_before_any_writes
1 failed in 0.98s
```
