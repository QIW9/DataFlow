# B44 · 限制批量 SQL 等待并丢弃迟到结果

**Enforce the batch deadline and discard late results**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b44-query-timeout`](https://github.com/QIW9/DataFlow/tree/fix/b44-query-timeout) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [60a7097](https://github.com/QIW9/DataFlow/commit/60a7097f11db78c0f2d543be317d7456fff333dd) · `60a7097f11db78c0f2d543be317d7456fff333dd` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...60a7097f11db78c0f2d543be317d7456fff333dd) |

## 修复说明

线程池退出仍等待工作线程，工作线程能修改共享结果。为执行与解释路径使用单调时钟、每条查询预算和总批预算。配置 SQLite 锁等待及进度回调，仅调用方提交及时结果，停止等待并取消排队任务。

### 验证与兼容性

同样 6.2 秒锁下约 5.004 秒返回空集合，无锁约 0.007 秒保留 ID 0。另测快慢查询并存和解释路径。整批预算为单条超时乘查询数，无法保证强制停止任意外部驱动或同步预处理。

## What changed and why

Executor cleanup waited for workers that could still mutate results. Use monotonic per-query and batch deadlines for execution and explain. Bound SQLite lock waits and use a progress callback. Only the caller accepts timely results, cancels queued work and stops waiting.

### Verification and compatibility

The same lock returned no rows in about 5.004 seconds. Unlocked execution kept ID 0 in about 0.007 seconds. Also tested mixed fast and slow queries and explain. Batch budget equals timeout times query count. Arbitrary external drivers and synchronous preprocessing cannot be forcibly interrupted by this mechanism.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · SQLite 3.42.0 · local files

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `4 failed in 5.36s` |
| 修复及相关测试 / Fix and related checks | `5 passed in 4.96s` |

从 `doc` 根目录运行以下命令，可复现故障并验证修复。两次运行的测试范围可在[清单](../repro/cases.json)中按 `B44` 核对。

Run from the `doc` checkout to reproduce and verify. Look up `B44` in the [manifest](../repro/cases.json) for the exact tests on each side.

```bash
python docs/bugfixes/repro/with_services.py B44
```

以下为修复分支的 pytest 命令，需先配置上述环境和相应服务。 / The underlying command runs on the fix with the listed environment and services active.

```bash
python -B -m pytest -q -ra --tb=short -p no:cacheprovider test/cpu_only/test_query_timeout.py test/cpu_only/test_text2sql_compare_missing_db.py
```

## 变更文件 / Changed files

- [`dataflow/utils/text2sql/database_manager.py`](https://github.com/QIW9/DataFlow/blob/60a7097f11db78c0f2d543be317d7456fff333dd/dataflow/utils/text2sql/database_manager.py)
- [`test/cpu_only/test_query_timeout.py`](https://github.com/QIW9/DataFlow/blob/60a7097f11db78c0f2d543be317d7456fff333dd/test/cpu_only/test_query_timeout.py)
