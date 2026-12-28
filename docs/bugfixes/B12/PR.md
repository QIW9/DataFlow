# B12 · 退出时刷新所有待写的延迟存储

**Flush every live lazy writer on termination**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b12-lazy-signals`](https://github.com/QIW9/DataFlow/tree/fix/b12-lazy-signals) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [a51ed30](https://github.com/QIW9/DataFlow/commit/a51ed301f07e7d8f54706fbfeb0b4e66e58d807e) · `a51ed301f07e7d8f54706fbfeb0b4e66e58d807e` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...a51ed301f07e7d8f54706fbfeb0b4e66e58d807e) |

## 修复说明

逐实例注册会覆盖前一个信号处理器，弱引用还可能提前失效。统一退出回调，仅在有待保存数据时保留实例，逐个刷新并转交已有处理器。

### 验证与兼容性

POSIX 子进程释放局部引用后，正常退出和 `SIGTERM` 均写出三份正确文件，退出码分别为 0 和 −15。`SIGKILL`、断电或无法注册信号时无法保证刷盘。

## What changed and why

Per-instance signal hooks replaced one another and weak references could expire. Share shutdown hooks, keep pending writers alive, flush each independently and chain the previous handler.

### Verification and compatibility

After local references were released, normal exit and `SIGTERM` both produced all three files. POSIX return codes were 0 and −15. There is no flush guarantee for `SIGKILL`, power loss or unavailable signal hooks.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · POSIX · Python subprocess · SIGTERM

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `2 failed in 1.99s` |
| 修复及相关测试 / Fix and related checks | `19 passed in 8.99s` |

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

- [`dataflow/utils/storage.py`](https://github.com/QIW9/DataFlow/blob/a51ed301f07e7d8f54706fbfeb0b4e66e58d807e/dataflow/utils/storage.py)
- [`test/cpu_only/test_lazy_signals.py`](https://github.com/QIW9/DataFlow/blob/a51ed301f07e7d8f54706fbfeb0b4e66e58d807e/test/cpu_only/test_lazy_signals.py)
