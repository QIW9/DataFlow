# B40 · 关闭的连接池抛出声明的异常

**Raise the declared exception after pool closure**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b40-closed-pool`](https://github.com/QIW9/DataFlow/tree/fix/b40-closed-pool) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [82165ec](https://github.com/QIW9/DataFlow/commit/82165ecfd05399a6de04063be8d374ef867764bb) · `82165ecfd05399a6de04063be8d374ef867764bb` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...82165ecfd05399a6de04063be8d374ef867764bb) |

## 修复说明

异常类型定义在类内部，错误分支却按全局名称查找。改为通过 `self.ClickHousePoolError` 访问。

### 验证与兼容性

关闭前读取五条并完成一次写入，关闭状态为真，旧实例按预期报 `Pool is closed`。B01 中重新向工厂申请连接池的行为另行处理。

## What changed and why

The error is nested in the class but the closed branch looked it up as a global. Access it through `self.ClickHousePoolError`.

### Verification and compatibility

Read five records and wrote once before closure. The status then reported closed and the old instance raised `Pool is closed`. A fresh lookup through the factory is covered separately by B01.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · ClickHouse 25.8.12.129 · clickhouse-driver 0.2.11 · Memory tables

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `1 failed in 1.17s` |
| 修复及相关测试 / Fix and related checks | `1 passed in 1.22s` |

从 `doc` 根目录运行以下命令，可复现故障并验证修复。两次运行的测试范围可在[清单](../repro/cases.json)中按 `B40` 核对。

Run from the `doc` checkout to reproduce and verify. Look up `B40` in the [manifest](../repro/cases.json) for the exact tests on each side.

```bash
python docs/bugfixes/repro/with_services.py B40
```

以下为修复分支的 pytest 命令，需先配置上述环境和相应服务。 / The underlying command runs on the fix with the listed environment and services active.

```bash
python -B -m pytest -q -ra --tb=short -p no:cacheprovider test/cpu_only/test_closed_pool.py
```

## 变更文件 / Changed files

- [`dataflow/utils/db_pool/myscale_pool.py`](https://github.com/QIW9/DataFlow/blob/82165ecfd05399a6de04063be8d374ef867764bb/dataflow/utils/db_pool/myscale_pool.py)
- [`test/cpu_only/test_closed_pool.py`](https://github.com/QIW9/DataFlow/blob/82165ecfd05399a6de04063be8d374ef867764bb/test/cpu_only/test_closed_pool.py)
