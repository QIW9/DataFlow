# B03 · 按有效记录对齐 JSONL 续跑游标

**Align JSONL batch boundaries across readers**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b03-jsonl-resume`](https://github.com/QIW9/DataFlow/tree/fix/b03-jsonl-resume) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [54bb4ec](https://github.com/QIW9/DataFlow/commit/54bb4ecc6e1d495976fe0d7b10f01ea1ac7571bd) · `54bb4ecc6e1d495976fe0d7b10f01ea1ac7571bd` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...54bb4ecc6e1d495976fe0d7b10f01ea1ac7571bd) |

## 修复说明

流式按物理行分批，物化按有效记录分批。先跳过空行，再按记录计数，给清单标明批次语义。若旧清单在含空行的原始输入上有无法判定的活动游标，则拒绝继续并提示换目录。

### 验证与兼容性

显式和自动检查点的双向切换均通过。另做 24 次子进程强制终止与恢复，逐条检查 1,800 或 1,500 个 ID，缺失和重复均为零。

## What changed and why

The streaming reader counted physical lines while materialized reads counted records. Skip blanks before counting and mark logical batches in the manifest. Reject an ambiguous active legacy cursor on a source with blank lines and request a fresh checkpoint directory.

### Verification and compatibility

Both directions passed with explicit and automatic checkpoints. In 24 additional child-process kill and restart runs, all 1,800 or 1,500 IDs were present in order with zero duplicates.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · pandas 2.3.3 · NumPy 1.26.4 · local filesystem

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `4 failed in 1.14s` |
| 修复及相关测试 / Fix and related checks | `77 passed in 3.32s` |

从 `doc` 根目录运行以下命令，可复现故障并验证修复。两次运行的测试范围可在[清单](../repro/cases.json)中按 `B03` 核对。

Run from the `doc` checkout to reproduce and verify. Look up `B03` in the [manifest](../repro/cases.json) for the exact tests on each side.

```bash
python docs/bugfixes/repro/with_services.py B03
```

以下为修复分支的 pytest 命令，需先配置上述环境和相应服务。 / The underlying command runs on the fix with the listed environment and services active.

```bash
python -B -m pytest -q -ra --tb=short -p no:cacheprovider test/cpu_only/test_jsonl_resume.py test/cpu_only/test_pipeline_enhanced_checkpoint.py test/cpu_only/test_pipeline_enhanced_checkpoint_formats.py test/cpu_only/test_stream_storage_record_contract.py test/cpu_only/test_stream_storage_batch_index.py
```

## 变更文件 / Changed files

- [`dataflow/utils/pipeline_checkpoint.py`](https://github.com/QIW9/DataFlow/blob/54bb4ecc6e1d495976fe0d7b10f01ea1ac7571bd/dataflow/utils/pipeline_checkpoint.py)
- [`dataflow/utils/storage.py`](https://github.com/QIW9/DataFlow/blob/54bb4ecc6e1d495976fe0d7b10f01ea1ac7571bd/dataflow/utils/storage.py)
- [`test/cpu_only/test_jsonl_resume.py`](https://github.com/QIW9/DataFlow/blob/54bb4ecc6e1d495976fe0d7b10f01ea1ac7571bd/test/cpu_only/test_jsonl_resume.py)
