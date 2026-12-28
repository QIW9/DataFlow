# B44 · 超时警告后仍等待并采用超时查询结果

**A timed-out SQL query still blocks and later counts as a success**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [PR 文稿 / PR draft](PR.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 优先级 / Priority | P2 |
| 复现基线 / Reproduced on | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 环境 / Environment | DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · SQLite 3.42.0 · local files |
| 回归用例 / Regression | [`test/cpu_only/test_query_timeout.py`](https://github.com/QIW9/DataFlow/blob/60a7097f11db78c0f2d543be317d7456fff333dd/test/cpu_only/test_query_timeout.py) |

## 复现步骤与实际结果

一个连接持有 SQLite 独占锁 6.2 秒，另一个连接以 `query_timeout=5` 执行过滤。原版先警告超时，约 6.24 秒后仍将迟到的 ID 0 计为成功。

### 预期结果

超时结果应保持失败，已经按时返回的其他查询也不应被迟到线程改写。

## Steps and observed behavior

Hold an exclusive SQLite lock for 6.2 seconds and run the filter on another connection with `query_timeout=5`. The old code warns at timeout, waits about 6.24 seconds and accepts late ID 0.

### Expected behavior

Timed-out results must stay failed and late workers must not alter on-time results.

## 基线复现 / Baseline replay

仅将该分支的新增回归测试复制到临时基线目录，业务代码保持基线版本。请先按[环境说明](../VERIFICATION.md)准备，再从 `doc` 根目录运行。

Copy only the new regression test to a temporary export of the base. The application code stays at the base revision. Prepare the [environment](../VERIFICATION.md) and run from the `doc` checkout.

```bash
python docs/bugfixes/repro/with_services.py B44 --stage base
```

实际失败用例及 pytest 摘要如下。复现脚本核对这些失败项，符合预期时自身返回成功。

The following test IDs failed on the base. The wrapper succeeds when pytest reproduces this failure set.

```text
test/cpu_only/test_query_timeout.py::test_locked_database_cannot_publish_late_rows[False]
test/cpu_only/test_query_timeout.py::test_locked_database_cannot_publish_late_rows[True]
test/cpu_only/test_query_timeout.py::test_filter_drops_timed_out_query
test/cpu_only/test_query_timeout.py::test_slow_query_cannot_change_fast_result
4 failed in 5.36s
```
