# B04 · 阻止旧式重算覆盖检查点持有的文件

**Prevent stale manifests from truncating recomputed output**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b04-manifest-recompute`](https://github.com/QIW9/DataFlow/tree/fix/b04-manifest-recompute) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [7fcd81a](https://github.com/QIW9/DataFlow/commit/7fcd81afbc614cdb1e5475534e81d48984d36120) · `7fcd81afbc614cdb1e5475534e81d48984d36120` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...7fcd81afbc614cdb1e5475534e81d48984d36120) |

## 修复说明

关闭续跑会走旧执行器，覆写文件却保留原清单。收集本次请求的输出路径，与自动检查点的文件表求交集，发生重叠即提前报错。

### 验证与兼容性

三类文件存储均拒绝同名重算，新前缀可产出两行，恢复后旧文件仍逐字节一致。冲突时调用方需要明确换目录或前缀。

## What changed and why

Disabling resume used a legacy writer that left the automatic manifest behind. Compare requested output paths with its file list and reject an overlap before executing the pipeline.

### Verification and compatibility

Regular, batched and streaming storage reject conflicting reruns. A new prefix yields two rows and the old output stays byte-identical on resume. Callers must choose a fresh location for a conflicting recomputation.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · pandas 2.3.3 · NumPy 1.26.4 · local filesystem

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `3 failed in 1.06s` |
| 修复及相关测试 / Fix and related checks | `48 passed in 3.30s` |

从 `doc` 根目录运行以下命令，可复现故障并验证修复。两次运行的测试范围可在[清单](../repro/cases.json)中按 `B04` 核对。

Run from the `doc` checkout to reproduce and verify. Look up `B04` in the [manifest](../repro/cases.json) for the exact tests on each side.

```bash
python docs/bugfixes/repro/with_services.py B04
```

以下为修复分支的 pytest 命令，需先配置上述环境和相应服务。 / The underlying command runs on the fix with the listed environment and services active.

```bash
python -B -m pytest -q -ra --tb=short -p no:cacheprovider test/cpu_only/test_manifest_recompute.py test/cpu_only/test_pipeline_enhanced_checkpoint.py test/cpu_only/test_pipeline_whole_file_checkpoint.py test/cpu_only/test_pipeline_compile_lifecycle.py
```

## 变更文件 / Changed files

- [`dataflow/utils/pipeline_runner.py`](https://github.com/QIW9/DataFlow/blob/7fcd81afbc614cdb1e5475534e81d48984d36120/dataflow/utils/pipeline_runner.py)
- [`test/cpu_only/test_manifest_recompute.py`](https://github.com/QIW9/DataFlow/blob/7fcd81afbc614cdb1e5475534e81d48984d36120/test/cpu_only/test_manifest_recompute.py)
