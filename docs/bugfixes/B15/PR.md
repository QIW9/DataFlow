# B15 · 按实际输入格式读取 Excel

**Detect Excel inputs independently of the output format**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b15-excel-input`](https://github.com/QIW9/DataFlow/tree/fix/b15-excel-input) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [9168c15](https://github.com/QIW9/DataFlow/commit/9168c15eff29a0931f0f69b049c09c8d839dc708) · `9168c15eff29a0931f0f69b049c09c8d839dc708` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...9168c15eff29a0931f0f69b049c09c8d839dc708) |

## 修复说明

Excel 分支误查输出缓存类型。改为检查传入的 `file_type`，其余格式分派保持原逻辑。

### 验证与兼容性

用 `openpyxl 3.1.5` 创建并回读实际工作簿，三种目标格式都通过。该分支仍要求另行安装 Excel 引擎。

## What changed and why

Excel dispatch examined the output cache type. Check the input `file_type` and leave the other dispatch rules intact.

### Verification and compatibility

Created and reopened a real workbook with `openpyxl 3.1.5` and checked all three destinations. The Excel engine still needs to be installed separately.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · openpyxl 3.1.5 · pandas 2.3.3

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `2 failed, 1 passed in 1.19s` |
| 修复及相关测试 / Fix and related checks | `27 passed in 1.49s` |

从 `doc` 根目录运行以下命令，可复现故障并验证修复。两次运行的测试范围可在[清单](../repro/cases.json)中按 `B15` 核对。

Run from the `doc` checkout to reproduce and verify. Look up `B15` in the [manifest](../repro/cases.json) for the exact tests on each side.

```bash
python docs/bugfixes/repro/with_services.py B15
```

以下为修复分支的 pytest 命令，需先配置上述环境和相应服务。 / The underlying command runs on the fix with the listed environment and services active.

```bash
python -B -m pytest -q -ra --tb=short -p no:cacheprovider test/cpu_only/test_excel_input.py test/cpu_only/test_storage_format_contract.py test/cpu_only/test_pipeline_whole_file_checkpoint.py
```

## 变更文件 / Changed files

- [`dataflow/utils/storage.py`](https://github.com/QIW9/DataFlow/blob/9168c15eff29a0931f0f69b049c09c8d839dc708/dataflow/utils/storage.py)
- [`test/cpu_only/test_excel_input.py`](https://github.com/QIW9/DataFlow/blob/9168c15eff29a0931f0f69b049c09c8d839dc708/test/cpu_only/test_excel_input.py)
