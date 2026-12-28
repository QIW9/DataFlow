# B27 · 批量知识分块会把上一文档正文挂到下一文档

**Batch chunking can attach a document's text to the next file**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [PR 文稿 / PR draft](PR.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 优先级 / Priority | P1 |
| 复现基线 / Reproduced on | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 环境 / Environment | DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · chonkie 1.3.1 · all-MiniLM-L6-v2 tokenizer |
| 回归用例 / Regression | [`test/cpu_only/test_document_alignment.py`](https://github.com/QIW9/DataFlow/blob/8270d95ce7c6ecbe113119dbc1a6da4982719b3f/test/cpu_only/test_document_alignment.py) |

## 复现步骤与实际结果

第一个 JSON 含 `text="red apple"` 和 `content="green grass"`，第二个只有 `source`，第三个是正常 Markdown。首个文件贡献多段正文，下一文件可能收到前一份内容，加入第三个文件还可能触发索引错误。

### 预期结果

每个文件对应一个输出位置，缺少可识别正文的记录留空，其余文件只能引用各自正文。

## Steps and observed behavior

Give the first JSON file `text="red apple"` and `content="green grass"`, the second only `source` and the third valid Markdown. Multiple values from the first file can land on the next record or cause an index error when the third file is included.

### Expected behavior

Each file needs exactly one output position. A document with no recognized body gets an empty path. Other files must reference only their own text.

## 基线复现 / Baseline replay

仅将该分支的新增回归测试复制到临时基线目录，业务代码保持基线版本。请先按[环境说明](../VERIFICATION.md)准备，再从 `doc` 根目录运行。

Copy only the new regression test to a temporary export of the base. The application code stays at the base revision. Prepare the [environment](../VERIFICATION.md) and run from the `doc` checkout.

```bash
python docs/bugfixes/repro/with_services.py B27 --stage base
```

实际失败用例及 pytest 摘要如下。复现脚本核对这些失败项，符合预期时自身返回成功。

The following test IDs failed on the base. The wrapper succeeds when pytest reproduces this failure set.

```text
test/cpu_only/test_document_alignment.py::test_files_keep_their_text_slots[a.json-{"text":"red apple", "content":"green grass"}]
test/cpu_only/test_document_alignment.py::test_files_keep_their_text_slots[a.jsonl-{"content":"red apple", "body":"green grass"}\n]
test/cpu_only/test_document_alignment.py::test_files_keep_their_text_slots[a.json-[{"text":"red apple"}, {"missing":"value"}]]
3 failed in 8.92s
```
