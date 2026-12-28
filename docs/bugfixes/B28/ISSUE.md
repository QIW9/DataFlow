# B28 · 同名输出覆盖，多个路径最后指向同一份内容

**Different documents overwrite one another when output names collide**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [PR 文稿 / PR draft](PR.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 优先级 / Priority | P1 |
| 复现基线 / Reproduced on | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 环境 / Environment | DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · Qwen2.5-0.5B-Instruct · MiniLM tokenizer · pypdf 7.4.2 · trafilatura 2.4.0 |
| 回归用例 / Regression | [`test/cpu_only/test_output_collisions.py`](https://github.com/QIW9/DataFlow/blob/02d814387205e3425143c1987059e94ee3ace796/test/cpu_only/test_output_collisions.py) |

## 复现步骤与实际结果

用 `book.txt` 和 `book.md` 生成分块或模型文本，转换不同目录中的同名 HTML，或以相同名称合并两组 PDF。返回的多个路径可能指向最后写入的那份内容。

### 预期结果

每条记录都能通过返回路径独立取回其内容，已有文件不得被后续同名输出覆盖。

## Steps and observed behavior

Generate chunks or model text from `book.txt` and `book.md`, convert same-named HTML files in different directories, or merge PDFs sharing one requested name. Multiple returned paths can all point to the last output.

### Expected behavior

Every returned path must retrieve its own record's content. A later name collision must preserve the existing file.

## 基线复现 / Baseline replay

仅将该分支的新增回归测试复制到临时基线目录，业务代码保持基线版本。请先按[环境说明](../VERIFICATION.md)准备，再从 `doc` 根目录运行。

Copy only the new regression test to a temporary export of the base. The application code stays at the base revision. Prepare the [environment](../VERIFICATION.md) and run from the `doc` checkout.

```bash
python docs/bugfixes/repro/with_services.py B28 --stage base
```

实际失败用例及 pytest 摘要如下。复现脚本核对这些失败项，符合预期时自身返回成功。

The following test IDs failed on the base. The wrapper succeeds when pytest reproduces this failure set.

```text
test/cpu_only/test_output_collisions.py::test_chunk_files_with_identical_stems
test/cpu_only/test_output_collisions.py::test_articles_in_different_directories
test/cpu_only/test_output_collisions.py::test_merged_pdfs_with_duplicate_names
test/cpu_only/test_output_collisions.py::test_generated_documents_have_distinct_paths
4 failed, 1 warning in 15.10s
```
