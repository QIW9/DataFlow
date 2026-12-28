# B14 · 将来源位置和行偏移传给 Ray 工作组

**Retain row provenance across worker batches**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b14-ray-source-location`](https://github.com/QIW9/DataFlow/tree/fix/b14-ray-source-location) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [a378e07](https://github.com/QIW9/DataFlow/commit/a378e073a1a494802db1c5c28b15c5d877336ec4) · `a378e073a1a494802db1c5c28b15c5d877336ec4` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...a378e073a1a494802db1c5c28b15c5d877336ec4) |

## 修复说明

转字典后重建表时丢失了来源属性和批次偏移。按组传递来源位置切片。优先读取显式行偏移，否则按外层批次位置计算。再加上组内起点，交给工作进程评估。

### 验证与兼容性

本机真实 Ray 与 RayOrch 运行两个副本，回读八个 ID 和全部错误行号。另传入偏移 3，逻辑行随之移至 5、7、9、11，物理行保持 2、5、7、9。只有上游提供来源元数据时才能附带物理位置。

## What changed and why

Rebuilding frames from dictionaries dropped provenance and batch offsets. Send each group its source-location slice. Add the group start to the explicit row offset or the offset calculated from the outer batch. Use this value during evaluation.

### Verification and compatibility

Ran two replicas with local Ray and RayOrch and checked all eight IDs and every error position. An explicit offset of three moved the logical rows to 5, 7, 9 and 11 while physical lines stayed at 2, 5, 7 and 9. Physical locations are available when supplied by the source reader.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · Ray 2.61.0 · RayOrch 0.1.2 · 2 replicas

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `1 failed in 8.71s` |
| 修复及相关测试 / Fix and related checks | `45 passed in 8.58s` |

从 `doc` 根目录运行以下命令，可复现故障并验证修复。两次运行的测试范围可在[清单](../repro/cases.json)中按 `B14` 核对。

Run from the `doc` checkout to reproduce and verify. Look up `B14` in the [manifest](../repro/cases.json) for the exact tests on each side.

```bash
python docs/bugfixes/repro/with_services.py B14
```

以下为修复分支的 pytest 命令，需先配置上述环境和相应服务。 / The underlying command runs on the fix with the listed environment and services active.

```bash
PYTHONPATH="$PWD" python -B -m pytest -q -ra --tb=short -p no:cacheprovider test/cpu_only/test_ray_source_location.py test/cpu_only/test_training_operator_standardization.py test/cpu_only/test_jsonl_read_policy.py
```

## 变更文件 / Changed files

- [`dataflow/rayorch/accelerated_op.py`](https://github.com/QIW9/DataFlow/blob/a378e073a1a494802db1c5c28b15c5d877336ec4/dataflow/rayorch/accelerated_op.py)
- [`dataflow/utils/training_operator_batch.py`](https://github.com/QIW9/DataFlow/blob/a378e073a1a494802db1c5c28b15c5d877336ec4/dataflow/utils/training_operator_batch.py)
- [`test/cpu_only/test_ray_source_location.py`](https://github.com/QIW9/DataFlow/blob/a378e073a1a494802db1c5c28b15c5d877336ec4/test/cpu_only/test_ray_source_location.py)
