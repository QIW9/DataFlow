# B02 · 在文件写入和刷盘前保护输入源

**Refuse writes to the pipeline source**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b02-protect-source`](https://github.com/QIW9/DataFlow/tree/fix/b02-protect-source) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [449b476](https://github.com/QIW9/DataFlow/commit/449b476b8804f86771d3745d7207dfc99efa3762) · `449b476b8804f86771d3745d7207dfc99efa3762` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...449b476b8804f86771d3745d7207dfc99efa3762) |

## 修复说明

初始游标 −1 加一后映射到源文件，自动兼容路径还可能绕过检查点校验。统一在写入和延迟刷盘前检查步号、规范路径和已有文件身份，并在选择执行路径时拦截冲突。把原路径传给批次缓存，它在打开每个中间文件前也做同一校验。

### 验证与兼容性

覆盖普通、批量、流式和延迟文件存储，逐字节检查输入。验证了同名的首批和第二批缓存、硬链接、软链接及独立路径的正常写入。保护只适用于后续运行，已覆盖文件仍需从备份恢复。

## What changed and why

Incrementing the initial cursor of −1 selects the source at step zero. The automatic fallback could also bypass checkpoint checks. Validate the step, resolved path and existing file identity before writes and lazy flushes, and reject conflicts when choosing the execution path. Pass the original path to the batch cache and check it before opening each intermediate file.

### Verification and compatibility

Compared source bytes across regular, batched, streaming and lazy storage. Also checked name conflicts in the first and second batch caches, hard links, symbolic links and distinct paths. Existing overwritten inputs need recovery from a backup.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · pandas 2.3.3 · NumPy 1.26.4 · local filesystem

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `16 failed, 4 passed, 2 warnings in 1.13s` |
| 修复及相关测试 / Fix and related checks | `79 passed, 2 warnings in 3.33s` |

从 `doc` 根目录运行以下命令，可复现故障并验证修复。两次运行的测试范围可在[清单](../repro/cases.json)中按 `B02` 核对。

Run from the `doc` checkout to reproduce and verify. Look up `B02` in the [manifest](../repro/cases.json) for the exact tests on each side.

```bash
python docs/bugfixes/repro/with_services.py B02
```

以下为修复分支的 pytest 命令，需先配置上述环境和相应服务。 / The underlying command runs on the fix with the listed environment and services active.

```bash
python -B -m pytest -q -ra --tb=short -p no:cacheprovider test/cpu_only/test_protect_source.py test/cpu_only/test_lazy_file_storage_flush.py test/cpu_only/test_pipeline_whole_file_checkpoint.py test/cpu_only/test_pipeline_enhanced_checkpoint.py test/cpu_only/test_pipeline_compile_lifecycle.py test/cpu_only/test_batch_wrapper_dummy_storage.py
```

## 变更文件 / Changed files

- [`dataflow/utils/pipeline_checkpoint.py`](https://github.com/QIW9/DataFlow/blob/449b476b8804f86771d3745d7207dfc99efa3762/dataflow/utils/pipeline_checkpoint.py)
- [`dataflow/utils/pipeline_runner.py`](https://github.com/QIW9/DataFlow/blob/449b476b8804f86771d3745d7207dfc99efa3762/dataflow/utils/pipeline_runner.py)
- [`dataflow/utils/storage.py`](https://github.com/QIW9/DataFlow/blob/449b476b8804f86771d3745d7207dfc99efa3762/dataflow/utils/storage.py)
- [`dataflow/wrapper/batch_wrapper.py`](https://github.com/QIW9/DataFlow/blob/449b476b8804f86771d3745d7207dfc99efa3762/dataflow/wrapper/batch_wrapper.py)
- [`test/cpu_only/test_protect_source.py`](https://github.com/QIW9/DataFlow/blob/449b476b8804f86771d3745d7207dfc99efa3762/test/cpu_only/test_protect_source.py)
