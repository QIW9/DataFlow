# B15 · 更换输出格式后，同一份 Excel 输入无法读取

**Excel input support depends on the output extension**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [PR 文稿 / PR draft](PR.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 优先级 / Priority | P2 |
| 复现基线 / Reproduced on | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 环境 / Environment | DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · openpyxl 3.1.5 · pandas 2.3.3 |
| 回归用例 / Regression | [`test/cpu_only/test_excel_input.py`](https://github.com/QIW9/DataFlow/blob/9168c15eff29a0931f0f69b049c09c8d839dc708/test/cpu_only/test_excel_input.py) |

## 复现步骤与实际结果

安装 `openpyxl`，准备两行 XLSX。对同一文件执行小写转换，输出 XLSX 成功，改为 CSV 或 JSONL 报 `Unsupported file type: xlsx`。

### 预期结果

输入解析应由源文件类型决定，三种输出均应读回 abc 和 def。

## Steps and observed behavior

With `openpyxl` installed, lowercase a two-row XLSX file. XLSX output succeeds. CSV and JSONL output raise `Unsupported file type: xlsx` on the same source.

### Expected behavior

Select the parser from the source format. All three outputs must read back as abc and def.

## 基线复现 / Baseline replay

仅将该分支的新增回归测试复制到临时基线目录，业务代码保持基线版本。请先按[环境说明](../VERIFICATION.md)准备，再从 `doc` 根目录运行。

Copy only the new regression test to a temporary export of the base. The application code stays at the base revision. Prepare the [environment](../VERIFICATION.md) and run from the `doc` checkout.

```bash
python docs/bugfixes/repro/with_services.py B15 --stage base
```

实际失败用例及 pytest 摘要如下。复现脚本核对这些失败项，符合预期时自身返回成功。

The following test IDs failed on the base. The wrapper succeeds when pytest reproduces this failure set.

```text
test/cpu_only/test_excel_input.py::test_excel_input_is_independent_of_cache_format[csv]
test/cpu_only/test_excel_input.py::test_excel_input_is_independent_of_cache_format[jsonl]
2 failed, 1 passed in 1.19s
```
