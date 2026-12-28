# B12 · 退出时刷新所有待写的延迟存储

**Flush every live lazy writer on termination**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b12-lazy-signals`](https://github.com/QIW9/DataFlow/tree/fix/b12-lazy-signals) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [f3d452d](https://github.com/QIW9/DataFlow/commit/f3d452df4208cba17423798aeb3ce165c2fa5f02) · `f3d452df4208cba17423798aeb3ce165c2fa5f02` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...f3d452df4208cba17423798aeb3ce165c2fa5f02) |

## 修复说明

逐实例注册会覆盖前一个信号处理器，弱引用还可能提前失效。统一退出回调，逐个刷新待写实例，再转交已有处理器。同一存储的多个 `step()` 副本共用一个登记项，任一副本完成手动刷盘后都可释放它。

### 验证与兼容性

POSIX 子进程释放局部引用后，正常退出和 `SIGTERM` 均写出三份正确文件，退出码分别为 0 和 −15。另测 20 个实例手动刷盘，30 份文件逐一正确，40 个步骤副本全部释放。`SIGKILL`、断电或无法注册信号时无法保证刷盘。

## What changed and why

Per-instance signal hooks replaced one another and weak references could expire. Share shutdown hooks, flush pending writers independently and chain the previous handler. Shallow `step()` copies share one registration that an explicit flush through any view can release.

### Verification and compatibility

After local references were released, normal exit and `SIGTERM` both produced all three files. POSIX return codes were 0 and −15. Manually flushing 20 further stores produced 30 correct files and released all 40 step views. There is no flush guarantee for `SIGKILL`, power loss or unavailable signal hooks.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · POSIX · Python subprocess · SIGTERM

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `2 failed, 2 passed in 3.39s` |
| 修复及相关测试 / Fix and related checks | `21 passed in 9.30s` |

从 `doc` 根目录运行以下命令，可复现故障并验证修复。两次运行的测试范围可在[清单](../repro/cases.json)中按 `B12` 核对。

Run from the `doc` checkout to reproduce and verify. Look up `B12` in the [manifest](../repro/cases.json) for the exact tests on each side.

```bash
python docs/bugfixes/repro/with_services.py B12
```

以下为修复分支的 pytest 命令，需先配置上述环境和相应服务。 / The underlying command runs on the fix with the listed environment and services active.

```bash
python -B -m pytest -q -ra --tb=short -p no:cacheprovider test/cpu_only/test_lazy_signals.py test/cpu_only/test_lazy_file_storage_flush.py test/cpu_only/test_lazy_file_storage_flush_concurrency.py test/cpu_only/test_lazy_storage_dataframe_write.py test/cpu_only/test_lazy_file_storage_two_flush_order.py
```

## 变更文件 / Changed files

- [`dataflow/utils/storage.py`](https://github.com/QIW9/DataFlow/blob/f3d452df4208cba17423798aeb3ce165c2fa5f02/dataflow/utils/storage.py)
- [`test/cpu_only/test_lazy_signals.py`](https://github.com/QIW9/DataFlow/blob/f3d452df4208cba17423798aeb3ce165c2fa5f02/test/cpu_only/test_lazy_signals.py)
