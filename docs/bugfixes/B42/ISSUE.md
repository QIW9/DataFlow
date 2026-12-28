# B42 · 合法 SQLite 表名和列名在生成提示或回放时丢失

**SQLite schema prompts and replay lose valid quoted identifiers**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [PR 文稿 / PR draft](PR.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 优先级 / Priority | P1 |
| 复现基线 / Reproduced on | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 环境 / Environment | DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · SQLite 3.42.0 · local files |
| 回归用例 / Regression | [`test/cpu_only/test_sqlite_identifiers.py`](https://github.com/QIW9/DataFlow/blob/111349e4593d610037f2fef6e9ebab948f74c426/test/cpu_only/test_sqlite_identifiers.py) |

## 复现步骤与实际结果

创建含空格的表 `"sales details"`、保留字表 `"order"` 及特殊列名。直接 SQL 能执行，但提示中缺少列定义，将生成的样例插入语句在新库回放时报语法错误。

### 预期结果

结构提示应包含全部预期列。生成的建表和插入语句应能在新库还原样例值。

## Steps and observed behavior

Create tables named `"sales details"` and `"order"` with unusual column names. Direct queries work, but generated prompts lose column definitions and replaying the sample inserts in a new database fails.

### Expected behavior

Schema prompts must include all expected columns. Generated DDL and inserts should reproduce the sample values in a fresh database.

## 基线复现 / Baseline replay

仅将该分支的新增回归测试复制到临时基线目录，业务代码保持基线版本。请先按[环境说明](../VERIFICATION.md)准备，再从 `doc` 根目录运行。

Copy only the new regression test to a temporary export of the base. The application code stays at the base revision. Prepare the [environment](../VERIFICATION.md) and run from the `doc` checkout.

```bash
python docs/bugfixes/repro/with_services.py B42 --stage base
```

实际失败用例及 pytest 摘要如下。复现脚本核对这些失败项，符合预期时自身返回成功。

The following test IDs failed on the base. The wrapper succeeds when pytest reproduces this failure set.

```text
test/cpu_only/test_sqlite_identifiers.py::test_quoted_sqlite_schema_prompts_and_replay
1 failed in 1.09s
```
