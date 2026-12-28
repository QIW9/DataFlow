# B28 · 以独占创建方式区分同名输出

**Disambiguate colliding document output paths**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b28-output-collisions`](https://github.com/QIW9/DataFlow/tree/fix/b28-output-collisions) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [02d8143](https://github.com/QIW9/DataFlow/commit/02d814387205e3425143c1987059e94ee3ace796) · `02d814387205e3425143c1987059e94ee3ace796` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...02d814387205e3425143c1987059e94ee3ace796) |

## 修复说明

仅用文件主名或指定名称会发生冲突。四个写入入口统一以独占创建申请目标，冲突时依次使用 `_2`、`_3` 等后缀，返回实际文件名。

### 验证与兼容性

重新打开分块、Markdown、PDF 和本机 Qwen 产物，逐项核对内容、页数或响应。模型的两次响应分别命中各自文件。重跑可能产生新文件，后续步骤应使用返回路径。

## What changed and why

Stems and supplied names can collide. Use exclusive creation in all four writers, trying suffixes `_2`, `_3` and so on when occupied, and return the actual path.

### Verification and compatibility

Reopened chunk files, Markdown, PDFs and local Qwen outputs to check text, page counts or replies. Each of two model replies matched its own file. Reruns can create new files, so consume the returned paths.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · Qwen2.5-0.5B-Instruct · MiniLM tokenizer · pypdf 7.4.2 · trafilatura 2.4.0

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `4 failed, 1 warning in 15.10s` |
| 修复及相关测试 / Fix and related checks | `31 passed, 1 warning in 15.31s` |

从 `doc` 根目录运行以下命令，可复现故障并验证修复。两次运行的测试范围可在[清单](../repro/cases.json)中按 `B28` 核对。

Run from the `doc` checkout to reproduce and verify. Look up `B28` in the [manifest](../repro/cases.json) for the exact tests on each side.

```bash
python docs/bugfixes/repro/with_services.py B28
```

以下为修复分支的 pytest 命令，需先配置上述环境和相应服务。 / The underlying command runs on the fix with the listed environment and services active.

```bash
python -B -m pytest -q -ra --tb=short -p no:cacheprovider test/cpu_only/test_output_collisions.py test/cpu_only/test_kbc_chunk_long_document.py test/cpu_only/test_chunked_output_paths.py test/cpu_only/test_chunked_generator_failures.py
```

## 变更文件 / Changed files

- [`dataflow/operators/core_text/generate/chunked_prompted_generator.py`](https://github.com/QIW9/DataFlow/blob/02d814387205e3425143c1987059e94ee3ace796/dataflow/operators/core_text/generate/chunked_prompted_generator.py)
- [`dataflow/operators/knowledge_cleaning/generate/kbc_chunk_generator_batch.py`](https://github.com/QIW9/DataFlow/blob/02d814387205e3425143c1987059e94ee3ace796/dataflow/operators/knowledge_cleaning/generate/kbc_chunk_generator_batch.py)
- [`dataflow/operators/knowledge_cleaning/generate/mineru_operators.py`](https://github.com/QIW9/DataFlow/blob/02d814387205e3425143c1987059e94ee3ace796/dataflow/operators/knowledge_cleaning/generate/mineru_operators.py)
- [`dataflow/operators/pdf2vqa/generate/pdf_merger.py`](https://github.com/QIW9/DataFlow/blob/02d814387205e3425143c1987059e94ee3ace796/dataflow/operators/pdf2vqa/generate/pdf_merger.py)
- [`dataflow/utils/output_files.py`](https://github.com/QIW9/DataFlow/blob/02d814387205e3425143c1987059e94ee3ace796/dataflow/utils/output_files.py)
- [`test/cpu_only/test_output_collisions.py`](https://github.com/QIW9/DataFlow/blob/02d814387205e3425143c1987059e94ee3ace796/test/cpu_only/test_output_collisions.py)
