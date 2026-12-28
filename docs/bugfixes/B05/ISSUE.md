# B05 · 流式追加 CSV 时主键与金额写入错误列

**Streaming CSV appends can swap IDs and amounts**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [PR 文稿 / PR draft](PR.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 优先级 / Priority | P0 |
| 复现基线 / Reproduced on | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 环境 / Environment | DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · pandas 2.3.3 · NumPy 1.26.4 · local filesystem |
| 回归用例 / Regression | [`test/cpu_only/test_csv_schema.py`](https://github.com/QIW9/DataFlow/blob/446f58fc6578d9ba81b05407774d1342fc4e3965/test/cpu_only/test_csv_schema.py) |

## 复现步骤与实际结果

将 JSONL 首行按 `id,text,amount` 排列，次行按 `amount,text,id` 排列，每批一条输出 CSV。表头不变，第二行却写成 `200,two,2`，缺列时数据也会左移。

### 预期结果

第二行应是 `2,two,200`，缺列保留空格位，无法映射的新列应在追加前报告。

## Steps and observed behavior

Stream one JSONL record per batch to CSV. Order the first row as `id,text,amount` and the second as `amount,text,id`. Under the original header the second row becomes `200,two,2`. Missing fields also shift later values.

### Expected behavior

The second row should be `2,two,200`. Missing cells stay empty and unmapped new columns must be reported before append.

## 基线复现 / Baseline replay

仅将该分支的新增回归测试复制到临时基线目录，业务代码保持基线版本。请先按[环境说明](../VERIFICATION.md)准备，再从 `doc` 根目录运行。

Copy only the new regression test to a temporary export of the base. The application code stays at the base revision. Prepare the [environment](../VERIFICATION.md) and run from the `doc` checkout.

```bash
python docs/bugfixes/repro/with_services.py B05 --stage base
```

实际失败用例及 pytest 摘要如下。复现脚本核对这些失败项，符合预期时自身返回成功。

The following test IDs failed on the base. The wrapper succeeds when pytest reproduces this failure set.

```text
test/cpu_only/test_csv_schema.py::test_streaming_csv_keeps_field_names_and_missing_cells
test/cpu_only/test_csv_schema.py::test_extra_column_does_not_append_an_invalid_row
2 failed in 0.99s
```
