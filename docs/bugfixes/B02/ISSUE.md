# B02 · 漏调 step 或输出路径与输入相同时覆盖源文件

**A file write can overwrite its own source**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [PR 文稿 / PR draft](PR.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 优先级 / Priority | P0 |
| 复现基线 / Reproduced on | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 环境 / Environment | DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · pandas 2.3.3 · NumPy 1.26.4 · local filesystem |
| 回归用例 / Regression | [`test/cpu_only/test_protect_source.py`](https://github.com/QIW9/DataFlow/blob/449b476b8804f86771d3745d7207dfc99efa3762/test/cpu_only/test_protect_source.py) |

## 复现步骤与实际结果

在临时目录写入一行含 ABC 的 JSONL，构造 `FileStorage` 后直接 `write`。输入被新记录替换。即使先调 `step()`，若输入名是 `p_step1.jsonl`，目录相同且前缀为 `p`，小写算子仍会改写原件。使用 `BatchWrapper(batch_cache=True)` 时，名为 `p_step0_batch0.jsonl` 或 `p_step0_batch1.jsonl` 的输入也会被中间缓存改写。请仅用临时副本复现。

### 预期结果

在打开目标前拒绝无有效步号或输入输出指向同一文件的操作。路径分开时应正常生成小写结果。

## Steps and observed behavior

Write a disposable JSONL row containing ABC and call `FileStorage.write` before `step()`. The new record replaces the input. Even after `step()`, lowercasing rewrites the original if the input is `p_step1.jsonl` in the output directory with prefix `p`. With `BatchWrapper(batch_cache=True)`, intermediate caches can also overwrite inputs named `p_step0_batch0.jsonl` or `p_step0_batch1.jsonl`. Use a disposable copy.

### Expected behavior

Reject an invalid step or an output that aliases the input before opening the destination. Distinct paths must still produce lowercase output.

## 基线复现 / Baseline replay

仅将该分支的新增回归测试复制到临时基线目录，业务代码保持基线版本。请先按[环境说明](../VERIFICATION.md)准备，再从 `doc` 根目录运行。

Copy only the new regression test to a temporary export of the base. The application code stays at the base revision. Prepare the [environment](../VERIFICATION.md) and run from the `doc` checkout.

```bash
python docs/bugfixes/repro/with_services.py B02 --stage base
```

实际失败用例及 pytest 摘要如下。复现脚本核对这些失败项，符合预期时自身返回成功。

The following test IDs failed on the base. The wrapper succeeds when pytest reproduces this failure set.

```text
test/cpu_only/test_protect_source.py::test_source_bytes_are_preserved[no_step-FileStorage]
test/cpu_only/test_protect_source.py::test_source_bytes_are_preserved[no_step-BatchedFileStorage]
test/cpu_only/test_protect_source.py::test_source_bytes_are_preserved[no_step-StreamBatchedFileStorage]
test/cpu_only/test_protect_source.py::test_source_bytes_are_preserved[no_step-LazyFileStorage]
test/cpu_only/test_protect_source.py::test_source_bytes_are_preserved[manual-FileStorage]
test/cpu_only/test_protect_source.py::test_source_bytes_are_preserved[manual-BatchedFileStorage]
test/cpu_only/test_protect_source.py::test_source_bytes_are_preserved[manual-StreamBatchedFileStorage]
test/cpu_only/test_protect_source.py::test_source_bytes_are_preserved[manual-LazyFileStorage]
test/cpu_only/test_protect_source.py::test_source_bytes_are_preserved[automatic-FileStorage]
test/cpu_only/test_protect_source.py::test_source_bytes_are_preserved[automatic-BatchedFileStorage]
test/cpu_only/test_protect_source.py::test_source_bytes_are_preserved[automatic-StreamBatchedFileStorage]
test/cpu_only/test_protect_source.py::test_source_bytes_are_preserved[automatic-LazyFileStorage]
test/cpu_only/test_protect_source.py::test_source_aliases[symlink]
test/cpu_only/test_protect_source.py::test_source_aliases[hardlink]
test/cpu_only/test_protect_source.py::test_wrapper_batch_cache_cannot_overwrite_source[0]
test/cpu_only/test_protect_source.py::test_wrapper_batch_cache_cannot_overwrite_source[1]
16 failed, 4 passed, 2 warnings in 1.13s
```
