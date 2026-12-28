# B03 · 含空行的 JSONL 跨读取方式恢复，丢行或重复

**Switching JSONL readers during resume drops or duplicates records**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [PR 文稿 / PR draft](PR.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 优先级 / Priority | P0 |
| 复现基线 / Reproduced on | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 环境 / Environment | DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · pandas 2.3.3 · NumPy 1.26.4 · local filesystem |
| 回归用例 / Regression | [`test/cpu_only/test_jsonl_resume.py`](https://github.com/QIW9/DataFlow/blob/54bb4ecc6e1d495976fe0d7b10f01ea1ac7571bd/test/cpu_only/test_jsonl_resume.py) |

## 复现步骤与实际结果

在 12 条连续 ID 的 JSONL 中插入空行，每批 3 条。提交两批后中止，再从流式切换到物化读取或反向切换。续跑按相同批号跳到另一条记录，结果缺行或重复，任务仍可正常结束。

### 预期结果

无论恢复时使用哪种读取器，结果都应与从头执行的完整有序序列一致。

## Steps and observed behavior

Insert blank lines among 12 consecutive JSONL IDs. Stop after two batches of three, switch between streaming and materialized reading and resume. The same batch number points to a different record, so a successful run can omit or repeat rows.

### Expected behavior

Both readers must resume at the same logical record and produce the complete ordered sequence of a fresh run.

## 基线复现 / Baseline replay

仅将该分支的新增回归测试复制到临时基线目录，业务代码保持基线版本。请先按[环境说明](../VERIFICATION.md)准备，再从 `doc` 根目录运行。

Copy only the new regression test to a temporary export of the base. The application code stays at the base revision. Prepare the [environment](../VERIFICATION.md) and run from the `doc` checkout.

```bash
python docs/bugfixes/repro/with_services.py B03 --stage base
```

实际失败用例及 pytest 摘要如下。复现脚本核对这些失败项，符合预期时自身返回成功。

The following test IDs failed on the base. The wrapper succeeds when pytest reproduces this failure set.

```text
test/cpu_only/test_jsonl_resume.py::test_resume_cross_reader_with_blank_lines[True-True]
test/cpu_only/test_jsonl_resume.py::test_resume_cross_reader_with_blank_lines[True-False]
test/cpu_only/test_jsonl_resume.py::test_resume_cross_reader_with_blank_lines[False-True]
test/cpu_only/test_jsonl_resume.py::test_resume_cross_reader_with_blank_lines[False-False]
4 failed in 1.14s
```
