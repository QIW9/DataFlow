# B05 · 按既有表头追加 CSV 批次

**Align CSV batches with the original header**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b05-csv-schema`](https://github.com/QIW9/DataFlow/tree/fix/b05-csv-schema) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [446f58f](https://github.com/QIW9/DataFlow/commit/446f58fc6578d9ba81b05407774d1342fc4e3965) · `446f58fc6578d9ba81b05407774d1342fc4e3965` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...446f58fc6578d9ba81b05407774d1342fc4e3965) |

## 修复说明

首批写表头后，后续批次仍用各自列序。追加前读取已有 CSV 表头并按列名重排，缺列补空，额外列或重复列名直接拒绝。

### 验证与兼容性

用 `csv.DictReader` 核对三个字段和缺失 ID。额外列触发异常后已有文件字节不变。需要动态扩列的任务应预先确定输出列。

## What changed and why

Later batches used their own column order after the first header was written. Read the existing header, reindex by name, leave missing cells empty and reject extra or duplicate names.

### Verification and compatibility

Checked the three fields and a missing ID with `csv.DictReader`. An unexpected column leaves the existing file byte-identical. Workloads that add fields should establish the output schema up front.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · pandas 2.3.3 · NumPy 1.26.4 · local filesystem

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `2 failed in 0.99s` |
| 修复及相关测试 / Fix and related checks | `45 passed in 1.84s` |

从 `doc` 根目录运行以下命令，可复现故障并验证修复。两次运行的测试范围可在[清单](../repro/cases.json)中按 `B05` 核对。

Run from the `doc` checkout to reproduce and verify. Look up `B05` in the [manifest](../repro/cases.json) for the exact tests on each side.

```bash
python docs/bugfixes/repro/with_services.py B05
```

以下为修复分支的 pytest 命令，需先配置上述环境和相应服务。 / The underlying command runs on the fix with the listed environment and services active.

```bash
python -B -m pytest -q -ra --tb=short -p no:cacheprovider test/cpu_only/test_csv_schema.py test/cpu_only/test_batched_storage_zero_row_contract.py test/cpu_only/test_storage_format_contract.py test/cpu_only/test_pipeline_enhanced_checkpoint_formats.py
```

## 变更文件 / Changed files

- [`dataflow/utils/storage.py`](https://github.com/QIW9/DataFlow/blob/446f58fc6578d9ba81b05407774d1342fc4e3965/dataflow/utils/storage.py)
- [`test/cpu_only/test_csv_schema.py`](https://github.com/QIW9/DataFlow/blob/446f58fc6578d9ba81b05407774d1342fc4e3965/test/cpu_only/test_csv_schema.py)
