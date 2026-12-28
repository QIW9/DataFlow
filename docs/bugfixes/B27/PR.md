# B27 · 保持批量提取正文与源文件一一对应

**Associate each extracted text with its source document**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b27-document-alignment`](https://github.com/QIW9/DataFlow/tree/fix/b27-document-alignment) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [8270d95](https://github.com/QIW9/DataFlow/commit/8270d95ce7c6ecbe113119dbc1a6da4982719b3f) · `8270d95ce7c6ecbe113119dbc1a6da4982719b3f` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...8270d95ce7c6ecbe113119dbc1a6da4982719b3f) |

## 修复说明

原来每文件追加零至多段文本，却按文本下标回查源文件。为每个文件保留一个位置，JSON 和 JSONL 的每条记录依次选择 `text`、`content`、`body`。

### 验证与兼容性

对 JSON 对象、JSON 数组和 JSONL 分别搭配空正文与 Markdown，回读首尾文件得到各自内容，中间路径为空。只含其他自定义正文键的文件仍会留空。

## What changed and why

The reader appended zero or more texts per file, then used text positions as file indexes. Reserve one slot per file and choose `text`, `content` or `body` in that order for each JSON or JSONL record.

### Verification and compatibility

Paired JSON objects, arrays and JSONL with a missing body and Markdown. The first and last files retained their own text and the middle path stayed empty. Files containing only unsupported custom keys remain empty.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · chonkie 1.3.1 · all-MiniLM-L6-v2 tokenizer

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `3 failed in 8.92s` |
| 修复及相关测试 / Fix and related checks | `11 passed in 9.27s` |

从 `doc` 根目录运行以下命令，可复现故障并验证修复。两次运行的测试范围可在[清单](../repro/cases.json)中按 `B27` 核对。

Run from the `doc` checkout to reproduce and verify. Look up `B27` in the [manifest](../repro/cases.json) for the exact tests on each side.

```bash
python docs/bugfixes/repro/with_services.py B27
```

以下为修复分支的 pytest 命令，需先配置上述环境和相应服务。 / The underlying command runs on the fix with the listed environment and services active.

```bash
python -B -m pytest -q -ra --tb=short -p no:cacheprovider test/cpu_only/test_document_alignment.py test/cpu_only/test_kbc_chunk_long_document.py
```

## 变更文件 / Changed files

- [`dataflow/operators/knowledge_cleaning/generate/kbc_chunk_generator_batch.py`](https://github.com/QIW9/DataFlow/blob/8270d95ce7c6ecbe113119dbc1a6da4982719b3f/dataflow/operators/knowledge_cleaning/generate/kbc_chunk_generator_batch.py)
- [`test/cpu_only/test_document_alignment.py`](https://github.com/QIW9/DataFlow/blob/8270d95ce7c6ecbe113119dbc1a6da4982719b3f/test/cpu_only/test_document_alignment.py)
