# B04 · 阻止旧式重算覆盖检查点持有的文件

**Prevent stale manifests from truncating recomputed output**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b04-manifest-recompute`](https://github.com/QIW9/DataFlow/tree/fix/b04-manifest-recompute) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [6ef73fe](https://github.com/QIW9/DataFlow/commit/6ef73fe0546c62af14cc034a24bb418addf5d369) · `6ef73fe0546c62af14cc034a24bb418addf5d369` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...6ef73fe0546c62af14cc034a24bb418addf5d369) |

## 修复说明

关闭续跑会走旧执行器，覆写文件却保留原清单。每次进入兼容路径前核对输出及同目录自动清单的记录，拦截同名路径、符号链接和硬链接。

### 验证与兼容性

普通、批量、流式和延迟存储均拒绝同名重算，新前缀可产出两行，恢复后旧文件仍逐字节一致。冲突时需换目录或前缀。此保护针对自动清单，无法发现保存在其他目录的自定义清单。

## What changed and why

Disabling resume used a legacy writer that left the automatic manifest behind. Check the automatic manifest in the cache directory before every fallback. Reject conflicting paths and aliases, including hard links.

### Verification and compatibility

Regular, batched, streaming and lazy stores reject conflicting reruns. A new prefix yields two rows and the old output stays byte-identical on resume. Choose a fresh location for a conflicting recomputation. The guard covers automatic manifests and cannot discover custom manifests elsewhere.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · pandas 2.3.3 · NumPy 1.26.4 · local filesystem

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `6 failed in 1.15s` |
| 修复及相关测试 / Fix and related checks | `51 passed in 3.17s` |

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

- [`dataflow/utils/pipeline_runner.py`](https://github.com/QIW9/DataFlow/blob/6ef73fe0546c62af14cc034a24bb418addf5d369/dataflow/utils/pipeline_runner.py)
- [`test/cpu_only/test_manifest_recompute.py`](https://github.com/QIW9/DataFlow/blob/6ef73fe0546c62af14cc034a24bb418addf5d369/test/cpu_only/test_manifest_recompute.py)
