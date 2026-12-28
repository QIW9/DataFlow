# B04 · 关闭续跑重写文件后，旧清单能截断新结果

**A stale checkpoint can truncate a recomputed file**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [PR 文稿 / PR draft](PR.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 优先级 / Priority | P0 |
| 复现基线 / Reproduced on | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 环境 / Environment | DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · pandas 2.3.3 · NumPy 1.26.4 · local filesystem |
| 回归用例 / Regression | [`test/cpu_only/test_manifest_recompute.py`](https://github.com/QIW9/DataFlow/blob/6ef73fe0546c62af14cc034a24bb418addf5d369/test/cpu_only/test_manifest_recompute.py) |

## 复现步骤与实际结果

先以 `min_words=2` 运行 `WordNumberFilter`，再将阈值改为 1 并关闭续跑，在同一前缀重算。第三次恢复首轮配置时，旧清单仍按原长度截断新文件。审计样本从 117 字节截到 68 字节，末行 JSON 损坏。切到 `LazyFileStorage` 重算并刷盘也能触发同样的截断。

### 预期结果

重算前应识别仍由清单管理的输出，保留旧数据及清单，允许使用新目录或新前缀。

## Steps and observed behavior

Run `WordNumberFilter` with `min_words=2`, recompute under the same prefix with threshold 1 and resume disabled, then resume the original settings. The stale manifest truncates the new output to its old length. The audit fixture shrank from 117 to 68 bytes and ended in invalid JSON. Switching to `LazyFileStorage` to recompute and flush the file also reproduced truncation.

### Expected behavior

Identify outputs owned by a live manifest before recomputing. Preserve its files and allow a fresh directory or prefix.

## 基线复现 / Baseline replay

仅将该分支的新增回归测试复制到临时基线目录，业务代码保持基线版本。请先按[环境说明](../VERIFICATION.md)准备，再从 `doc` 根目录运行。

Copy only the new regression test to a temporary export of the base. The application code stays at the base revision. Prepare the [environment](../VERIFICATION.md) and run from the `doc` checkout.

```bash
python docs/bugfixes/repro/with_services.py B04 --stage base
```

实际失败用例及 pytest 摘要如下。复现脚本核对这些失败项，符合预期时自身返回成功。

The following test IDs failed on the base. The wrapper succeeds when pytest reproduces this failure set.

```text
test/cpu_only/test_manifest_recompute.py::test_legacy_rerun_cannot_invalidate_committed_output[FileStorage]
test/cpu_only/test_manifest_recompute.py::test_legacy_rerun_cannot_invalidate_committed_output[BatchedFileStorage]
test/cpu_only/test_manifest_recompute.py::test_legacy_rerun_cannot_invalidate_committed_output[StreamBatchedFileStorage]
test/cpu_only/test_manifest_recompute.py::test_switch_to_lazy_storage_cannot_replace_checkpoint_file[True]
test/cpu_only/test_manifest_recompute.py::test_switch_to_lazy_storage_cannot_replace_checkpoint_file[False]
test/cpu_only/test_manifest_recompute.py::test_recompute_cannot_overwrite_a_hard_link_to_a_committed_file
6 failed in 1.15s
```
