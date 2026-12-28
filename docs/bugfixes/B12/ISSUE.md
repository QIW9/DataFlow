# B12 · 同进程多个延迟写实例收到 SIGTERM 时仅写出最后一个

**SIGTERM flushes only the last lazy writer**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [PR 文稿 / PR draft](PR.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 优先级 / Priority | P1 |
| 复现基线 / Reproduced on | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 环境 / Environment | DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · POSIX · Python subprocess · SIGTERM |
| 回归用例 / Regression | [`test/cpu_only/test_lazy_signals.py`](https://github.com/QIW9/DataFlow/blob/f3d452df4208cba17423798aeb3ce165c2fa5f02/test/cpu_only/test_lazy_signals.py) |

## 复现步骤与实际结果

在同一子进程依次创建三份启用 `save_on_exit` 的延迟存储，各缓冲一次小写结果。就绪后发送 `SIGTERM`，仅最后一份写到磁盘。提前释放引用还会影响正常退出。

### 预期结果

每个仍待刷盘的实例都应有机会保存结果，同时保留原进程的信号处理语义。

## Steps and observed behavior

Buffer lowercase output in three lazy stores with `save_on_exit` in one child process. Send `SIGTERM` after it is ready. Only the last output reaches disk. Releasing references early also affects a normal exit.

### Expected behavior

Every pending writer should have an opportunity to flush while preserving the process's existing signal behavior.

## 基线复现 / Baseline replay

仅将该分支的新增回归测试复制到临时基线目录，业务代码保持基线版本。请先按[环境说明](../VERIFICATION.md)准备，再从 `doc` 根目录运行。

Copy only the new regression test to a temporary export of the base. The application code stays at the base revision. Prepare the [environment](../VERIFICATION.md) and run from the `doc` checkout.

```bash
python docs/bugfixes/repro/with_services.py B12 --stage base
```

实际失败用例及 pytest 摘要如下。复现脚本核对这些失败项，符合预期时自身返回成功。

The following test IDs failed on the base. The wrapper succeeds when pytest reproduces this failure set.

```text
test/cpu_only/test_lazy_signals.py::test_lazy_writers_share_a_shutdown_hook[True]
test/cpu_only/test_lazy_signals.py::test_lazy_writers_share_a_shutdown_hook[False]
2 failed, 2 passed in 3.39s
```
