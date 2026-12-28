# B07 · 传递空表结构并发布本轮空结果

**Propagate empty results and clear stale downstream rows**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b07-empty-pipeline`](https://github.com/QIW9/DataFlow/tree/fix/b07-empty-pipeline) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [dd305f6](https://github.com/QIW9/DataFlow/commit/dd305f6a25d40e10652664555e9b26da975d49b5) · `dd305f6a25d40e10652664555e9b26da975d49b5` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...dd305f6a25d40e10652664555e9b26da975d49b5) |

## 修复说明

空 JSONL 无法记录列结构，零批次还会绕过写入。用编译阶段的累计字段恢复中间空表的列，确保旧执行器在没有输入批时也发布本轮结果。

### 验证与兼容性

三类文件存储分别开关续跑，均产生空的末步文件。自动清单到达第 3 步，缺失 `answer` 的原始数据仍无法通过编译。

## What changed and why

Empty JSONL carries no schema and an empty iterator skipped the writer. Restore intermediate columns from compiled keys and execute the empty stage when the legacy iterator yields no batches.

### Verification and compatibility

All three storage modes published empty final files with resume on and off. The automatic manifest reached step 3. A source missing `answer` still failed compilation.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · pandas 2.3.3 · NumPy 1.26.4 · local filesystem

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `6 failed, 1 passed in 1.11s` |
| 修复及相关测试 / Fix and related checks | `68 passed in 3.17s` |

从 `doc` 根目录运行以下命令，可复现故障并验证修复。两次运行的测试范围可在[清单](../repro/cases.json)中按 `B07` 核对。

Run from the `doc` checkout to reproduce and verify. Look up `B07` in the [manifest](../repro/cases.json) for the exact tests on each side.

```bash
python docs/bugfixes/repro/with_services.py B07
```

以下为修复分支的 pytest 命令，需先配置上述环境和相应服务。 / The underlying command runs on the fix with the listed environment and services active.

```bash
python -B -m pytest -q -ra --tb=short -p no:cacheprovider test/cpu_only/test_empty_pipeline.py test/cpu_only/test_pipeline_enhanced_checkpoint.py test/cpu_only/test_pipeline_whole_file_checkpoint.py test/cpu_only/test_batched_storage_zero_row_contract.py test/cpu_only/test_pipeline_compile_lifecycle.py
```

## 变更文件 / Changed files

- [`dataflow/utils/pipeline_checkpoint.py`](https://github.com/QIW9/DataFlow/blob/dd305f6a25d40e10652664555e9b26da975d49b5/dataflow/utils/pipeline_checkpoint.py)
- [`dataflow/utils/pipeline_runner.py`](https://github.com/QIW9/DataFlow/blob/dd305f6a25d40e10652664555e9b26da975d49b5/dataflow/utils/pipeline_runner.py)
- [`dataflow/utils/storage.py`](https://github.com/QIW9/DataFlow/blob/dd305f6a25d40e10652664555e9b26da975d49b5/dataflow/utils/storage.py)
- [`test/cpu_only/test_empty_pipeline.py`](https://github.com/QIW9/DataFlow/blob/dd305f6a25d40e10652664555e9b26da975d49b5/test/cpu_only/test_empty_pipeline.py)
