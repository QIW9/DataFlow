# B38 · 统一使用从 1 开始的 ClickHouse 页码

**Use one-based ClickHouse page numbers**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b38-myscale-pagination`](https://github.com/QIW9/DataFlow/tree/fix/b38-myscale-pagination) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [59f4864](https://github.com/QIW9/DataFlow/commit/59f4864e561f9c1a7723a147af9b0ced1c039d16) · `59f4864e561f9c1a7723a147af9b0ced1c039d16` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...59f4864e561f9c1a7723a147af9b0ced1c039d16) |

## 修复说明

页码默认从零开始，计算偏移时又减一。改为第一页从 1 开始，在连接前校验两个参数。

### 验证与兼容性

本机 ClickHouse 默认读出五条，每页 2 条的四页长度为 2、2、1、0。两个参数分别拒绝零、负数、小数和布尔值。未对没有排序的任意表承诺稳定顺序。

## What changed and why

The default started at zero while the offset formula subtracted one. Start at page 1 and validate both arguments before connecting.

### Verification and compatibility

Local ClickHouse returned five rows by default and page lengths 2, 2, 1 and 0 at size 2. Both arguments rejected zero, negative, fractional and Boolean values. Tables without explicit ordering have no general order guarantee.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · ClickHouse 25.8.12.129 · clickhouse-driver 0.2.11 · Memory tables

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `9 failed in 1.19s` |
| 修复及相关测试 / Fix and related checks | `9 passed in 1.10s` |

从 `doc` 根目录运行以下命令，可复现故障并验证修复。两次运行的测试范围可在[清单](../repro/cases.json)中按 `B38` 核对。

Run from the `doc` checkout to reproduce and verify. Look up `B38` in the [manifest](../repro/cases.json) for the exact tests on each side.

```bash
python docs/bugfixes/repro/with_services.py B38
```

以下为修复分支的 pytest 命令，需先配置上述环境和相应服务。 / The underlying command runs on the fix with the listed environment and services active.

```bash
python -B -m pytest -q -ra --tb=short -p no:cacheprovider test/cpu_only/test_myscale_pagination.py
```

## 变更文件 / Changed files

- [`dataflow/utils/storage.py`](https://github.com/QIW9/DataFlow/blob/59f4864e561f9c1a7723a147af9b0ced1c039d16/dataflow/utils/storage.py)
- [`test/cpu_only/test_myscale_pagination.py`](https://github.com/QIW9/DataFlow/blob/59f4864e561f9c1a7723a147af9b0ced1c039d16/test/cpu_only/test_myscale_pagination.py)
