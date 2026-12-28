# B18 · 按行位置回写代码算子评分

**Assign evaluator scores by row position**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b18-code-row-alignment`](https://github.com/QIW9/DataFlow/tree/fix/b18-code-row-alignment) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [229df9b](https://github.com/QIW9/DataFlow/commit/229df9ba3ad259e3ae8f318bf4d3301654396f97) · `229df9ba3ad259e3ae8f318bf4d3301654396f97` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...229df9ba3ad259e3ae8f318bf4d3301654396f97) |

## 修复说明

循环中的位置整数被 `.at` 当成行标签。将计算好的分数按行位置整列赋值，保留每个输入位置的对应关系。

### 验证与兼容性

对自动生成、代码长度、文档质量、编码数据和文本组成五对算子逐项回读 JSONL，三种索引与标准索引的 30 组结果全部一致。

## What changed and why

The loop passed positional integers to label-based `.at`. Assign the computed score sequence by row position so each score stays with its input record.

### Verification and compatibility

Reopened JSONL from evaluator and filter pairs for generated code, length, document quality, encoded data and text composition. All 30 comparisons matched the range-index control.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · PyArrow 20.0.0 · pandas 2.3.3 · Parquet

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `28 failed, 2 passed in 1.86s` |
| 修复及相关测试 / Fix and related checks | `33 passed in 1.70s` |

从 `doc` 根目录运行以下命令，可复现故障并验证修复。两次运行的测试范围可在[清单](../repro/cases.json)中按 `B18` 核对。

Run from the `doc` checkout to reproduce and verify. Look up `B18` in the [manifest](../repro/cases.json) for the exact tests on each side.

```bash
python docs/bugfixes/repro/with_services.py B18
```

以下为修复分支的 pytest 命令，需先配置上述环境和相应服务。 / The underlying command runs on the fix with the listed environment and services active.

```bash
python -B -m pytest -q -ra --tb=short -p no:cacheprovider test/cpu_only/test_code_row_alignment.py test/cpu_only/test_code_file_type_content_filter.py
```

## 变更文件 / Changed files

- [`dataflow/operators/code/eval/code_auto_generated_sample_evaluator.py`](https://github.com/QIW9/DataFlow/blob/229df9ba3ad259e3ae8f318bf4d3301654396f97/dataflow/operators/code/eval/code_auto_generated_sample_evaluator.py)
- [`dataflow/operators/code/eval/code_document_quality_sample_evaluator.py`](https://github.com/QIW9/DataFlow/blob/229df9ba3ad259e3ae8f318bf4d3301654396f97/dataflow/operators/code/eval/code_document_quality_sample_evaluator.py)
- [`dataflow/operators/code/eval/code_encoded_data_sample_evaluator.py`](https://github.com/QIW9/DataFlow/blob/229df9ba3ad259e3ae8f318bf4d3301654396f97/dataflow/operators/code/eval/code_encoded_data_sample_evaluator.py)
- [`dataflow/operators/code/eval/code_length_sample_evaluator.py`](https://github.com/QIW9/DataFlow/blob/229df9ba3ad259e3ae8f318bf4d3301654396f97/dataflow/operators/code/eval/code_length_sample_evaluator.py)
- [`dataflow/operators/code/eval/code_text_composition_sample_evaluator.py`](https://github.com/QIW9/DataFlow/blob/229df9ba3ad259e3ae8f318bf4d3301654396f97/dataflow/operators/code/eval/code_text_composition_sample_evaluator.py)
- [`dataflow/operators/code/filter/code_autogen_filter.py`](https://github.com/QIW9/DataFlow/blob/229df9ba3ad259e3ae8f318bf4d3301654396f97/dataflow/operators/code/filter/code_autogen_filter.py)
- [`dataflow/operators/code/filter/code_doc_quality_filter.py`](https://github.com/QIW9/DataFlow/blob/229df9ba3ad259e3ae8f318bf4d3301654396f97/dataflow/operators/code/filter/code_doc_quality_filter.py)
- [`dataflow/operators/code/filter/code_encoded_data_filter.py`](https://github.com/QIW9/DataFlow/blob/229df9ba3ad259e3ae8f318bf4d3301654396f97/dataflow/operators/code/filter/code_encoded_data_filter.py)
- [`dataflow/operators/code/filter/code_length_filter.py`](https://github.com/QIW9/DataFlow/blob/229df9ba3ad259e3ae8f318bf4d3301654396f97/dataflow/operators/code/filter/code_length_filter.py)
- [`dataflow/operators/code/filter/code_text_composition_filter.py`](https://github.com/QIW9/DataFlow/blob/229df9ba3ad259e3ae8f318bf4d3301654396f97/dataflow/operators/code/filter/code_text_composition_filter.py)
- [`test/cpu_only/test_code_row_alignment.py`](https://github.com/QIW9/DataFlow/blob/229df9ba3ad259e3ae8f318bf4d3301654396f97/test/cpu_only/test_code_row_alignment.py)
