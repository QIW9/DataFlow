# B29 · 抓取失败提示作为普通知识文档流入下游

**A failed fetch becomes ordinary knowledge text**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [PR 文稿 / PR draft](PR.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 优先级 / Priority | P1 |
| 复现基线 / Reproduced on | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 环境 / Environment | DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · loopback HTTP · trafilatura 2.4.0 · MiniLM tokenizer |
| 回归用例 / Regression | [`test/cpu_only/test_fetch_failure.py`](https://github.com/QIW9/DataFlow/blob/1d359d5f5b439eed033c3c29234ea63066459f65/test/cpu_only/test_fetch_failure.py) |

## 复现步骤与实际结果

将返回 404 的本机 URL 与一份有效本地 HTML 依次交给 Markdown 转换器和批量分块器。失败记录得到包含抓取错误文案的 Markdown，后续将该文案当作正文。

### 预期结果

抓取或正文提取失败应保留行位置并返回空路径，不生成伪文档。正常文章仍能分块。

## Steps and observed behavior

Pass a local URL returning 404 and a valid local HTML file through Markdown conversion and batch chunking. The failed row receives a Markdown file containing the fetch diagnostic, which is then treated as content.

### Expected behavior

On failed fetch or empty extraction, keep the row with an empty path and publish no document. The valid article must still produce chunks.

## 基线复现 / Baseline replay

仅将该分支的新增回归测试复制到临时基线目录，业务代码保持基线版本。请先按[环境说明](../VERIFICATION.md)准备，再从 `doc` 根目录运行。

Copy only the new regression test to a temporary export of the base. The application code stays at the base revision. Prepare the [environment](../VERIFICATION.md) and run from the `doc` checkout.

```bash
python docs/bugfixes/repro/with_services.py B29 --stage base
```

实际失败用例及 pytest 摘要如下。复现脚本核对这些失败项，符合预期时自身返回成功。

The following test IDs failed on the base. The wrapper succeeds when pytest reproduces this failure set.

```text
test/cpu_only/test_fetch_failure.py::test_failed_fetch_does_not_publish_training_text
test/cpu_only/test_fetch_failure.py::test_empty_local_html_leaves_no_markdown
2 failed, 1 warning in 9.46s
```
