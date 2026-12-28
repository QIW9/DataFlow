# B01 · 按连接配置隔离 ClickHouse 连接池

**Isolate ClickHouse pools by connection settings**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b01-myscale-pool`](https://github.com/QIW9/DataFlow/tree/fix/b01-myscale-pool) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [5f70342](https://github.com/QIW9/DataFlow/commit/5f703425a194e0690c0212f41ced280f8ec13746) · `5f703425a194e0690c0212f41ced280f8ec13746` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...5f703425a194e0690c0212f41ced280f8ec13746) |

## 修复说明

模块只保存了首次建立的连接池，客户端的默认数据库随之固定。按主机、端口、用户、密码和数据库加锁查找连接池。表名由 SQL 决定，可以共享连接。再次申请已关闭的池时重新创建。

### 验证与兼容性

用独立原生客户端回查两库，两种顺序均仅第二库出现正确的小写值。另以 8 线程轮换 4 个数据库，每库 2 张表，重复 3 轮。基线每轮 80 次读、80 次写各仅 20 次正确，修复后每轮全部正确。每轮关闭 4 个池后重读均正确。使用本地 ClickHouse，未连接托管 MyScale。切换大量配置会保留多个池，部署时需考虑连接数。

## What changed and why

A module singleton retained the first client's default database. Look up pools under a lock by host, port, user, password and database. SQL selects the table, so changing only the table can reuse a pool. Replace a closed pool on the next lookup.

### Verification and compatibility

An independent native client found the correct lowercase value only in the second database in both orders. Three additional rounds used eight threads across four databases with two tables each. Only 20 of 80 reads and 20 of 80 writes per round were correct on the base. All matched after the fix, including reads after closing and reopening the four pools. Tests used local ClickHouse and excluded managed MyScale. Budget connections for multiple cached configurations.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · ClickHouse 25.8.12.129 · clickhouse-driver 0.2.11 · Memory tables

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `2 failed in 1.13s` |
| 修复及相关测试 / Fix and related checks | `2 passed in 1.09s` |

从 `doc` 根目录运行以下命令，可复现故障并验证修复。两次运行的测试范围可在[清单](../repro/cases.json)中按 `B01` 核对。

Run from the `doc` checkout to reproduce and verify. Look up `B01` in the [manifest](../repro/cases.json) for the exact tests on each side.

```bash
python docs/bugfixes/repro/with_services.py B01
```

以下为修复分支的 pytest 命令，需先配置上述环境和相应服务。 / The underlying command runs on the fix with the listed environment and services active.

```bash
python -B -m pytest -q -ra --tb=short -p no:cacheprovider test/cpu_only/test_myscale_pool.py
```

## 变更文件 / Changed files

- [`dataflow/utils/storage.py`](https://github.com/QIW9/DataFlow/blob/5f703425a194e0690c0212f41ced280f8ec13746/dataflow/utils/storage.py)
- [`test/cpu_only/test_myscale_pool.py`](https://github.com/QIW9/DataFlow/blob/5f703425a194e0690c0212f41ced280f8ec13746/test/cpu_only/test_myscale_pool.py)
