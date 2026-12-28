# B26 · 最短分块参数变更不影响短文档

**Knowledge chunk generators ignore their minimum token setting**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [PR 文稿 / PR draft](PR.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 优先级 / Priority | P2 |
| 复现基线 / Reproduced on | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 环境 / Environment | DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · chonkie 1.3.1 · all-MiniLM-L6-v2 tokenizer |
| 回归用例 / Regression | [`test/cpu_only/test_minimum_chunk.py`](https://github.com/QIW9/DataFlow/blob/965db80d9cc9e7063064ac30f33c493f878ea632/test/cpu_only/test_minimum_chunk.py) |

## 复现步骤与实际结果

对仅含 `red apple` 的文件使用 MiniLM 分词器，块长 16、重叠 0。普通和批量分块器在 `min_tokens_per_chunk` 为 1 和 10 时都输出同一个两词元短块。

### 预期结果

两入口应按实际词元数执行显式下限，等于下限的块保留，低于下限的块丢弃。

## Steps and observed behavior

Tokenize `red apple` with MiniLM, chunk size 16 and zero overlap. Both generators emit the same two-token chunk with `min_tokens_per_chunk` set to 1 or 10.

### Expected behavior

Both generators should enforce an explicit minimum using actual token counts, retaining equality and discarding shorter chunks.

## 基线复现 / Baseline replay

仅将该分支的新增回归测试复制到临时基线目录，业务代码保持基线版本。请先按[环境说明](../VERIFICATION.md)准备，再从 `doc` 根目录运行。

Copy only the new regression test to a temporary export of the base. The application code stays at the base revision. Prepare the [environment](../VERIFICATION.md) and run from the `doc` checkout.

```bash
python docs/bugfixes/repro/with_services.py B26 --stage base
```

实际失败用例及 pytest 摘要如下。复现脚本核对这些失败项，符合预期时自身返回成功。

The following test IDs failed on the base. The wrapper succeeds when pytest reproduces this failure set.

```text
test/cpu_only/test_minimum_chunk.py::test_token_minimum_includes_short_documents[10-0-False]
test/cpu_only/test_minimum_chunk.py::test_token_minimum_includes_short_documents[10-0-True]
2 failed, 4 passed in 10.16s
```
