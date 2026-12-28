# B11 · 隔离 LazyFileStorage 读取快照

**Isolate LazyFileStorage step snapshots**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b11-lazy-snapshots`](https://github.com/QIW9/DataFlow/tree/fix/b11-lazy-snapshots) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [4fefb73](https://github.com/QIW9/DataFlow/commit/4fefb73ce6ffdd6f2a4d494df46cc4402d7e01aa) · `4fefb73ce6ffdd6f2a4d494df46cc4402d7e01aa` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...4fefb73ce6ffdd6f2a4d494df46cc4402d7e01aa) |

## 修复说明

读取接口直接返回缓冲区对象。对首次载入、命中内存和磁盘回退读取统一复制表，并递归复制对象列中的可变值。

### 验证与兼容性

核对两份落盘文件、重置后的源缓存和二次读取的嵌套字典。读取大对象列时会增加复制开销。

## What changed and why

The read path exposed the buffer. Return frame snapshots on initial loads, cache hits and disk fallback, and deep-copy mutable values in object columns.

### Verification and compatibility

Verified both flushed files, the source after reset and the nested dictionary on a second read. Large object columns incur additional copying.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · pandas 2.3.3 · NumPy 1.26.4 · local filesystem

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `2 failed in 0.99s` |
| 修复及相关测试 / Fix and related checks | `19 passed in 7.04s` |

从 `doc` 根目录运行以下命令，可复现故障并验证修复。两次运行的测试范围可在[清单](../repro/cases.json)中按 `B11` 核对。

Run from the `doc` checkout to reproduce and verify. Look up `B11` in the [manifest](../repro/cases.json) for the exact tests on each side.

```bash
python docs/bugfixes/repro/with_services.py B11
```

以下为修复分支的 pytest 命令，需先配置上述环境和相应服务。 / The underlying command runs on the fix with the listed environment and services active.

```bash
python -B -m pytest -q -ra --tb=short -p no:cacheprovider test/cpu_only/test_lazy_snapshots.py test/cpu_only/test_lazy_file_storage_flush.py test/cpu_only/test_lazy_file_storage_flush_concurrency.py test/cpu_only/test_lazy_storage_dataframe_write.py test/cpu_only/test_lazy_file_storage_two_flush_order.py
```

## 变更文件 / Changed files

- [`dataflow/utils/storage.py`](https://github.com/QIW9/DataFlow/blob/4fefb73ce6ffdd6f2a4d494df46cc4402d7e01aa/dataflow/utils/storage.py)
- [`test/cpu_only/test_lazy_snapshots.py`](https://github.com/QIW9/DataFlow/blob/4fefb73ce6ffdd6f2a4d494df46cc4402d7e01aa/test/cpu_only/test_lazy_snapshots.py)
