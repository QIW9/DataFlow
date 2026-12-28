# B41 · 同名结果列覆盖，两个不同 SQL 被判等

**Duplicate SQLite column names can hide unequal query results**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [PR 文稿 / PR draft](PR.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 优先级 / Priority | P1 |
| 复现基线 / Reproduced on | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 环境 / Environment | DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · SQLite 3.42.0 · sqlite-vec 0.1.9 |
| 回归用例 / Regression | [`test/cpu_only/test_duplicate_sql_columns.py`](https://github.com/QIW9/DataFlow/blob/44880bc0ada3020fe5c8c2caed1e0dba2c496a4e/test/cpu_only/test_duplicate_sql_columns.py) |

## 复现步骤与实际结果

在 `cars` 上分别执行 `SELECT id AS id, name AS id FROM cars` 和 `SELECT id + 10 AS id, name AS id FROM cars`。第一列明显不同，SQLite 和 sqlite-vec 的比较却返回相等。

### 预期结果

每一列的值和同名列出现次数都应被保留。以上两条应不等，相同查询应相等。

## Steps and observed behavior

Compare `SELECT id AS id, name AS id FROM cars` with `SELECT id + 10 AS id, name AS id FROM cars` on `cars`. SQLite and sqlite-vec report equality even though the first column differs.

### Expected behavior

Preserve every column value and the number of occurrences of each label. The two queries must differ while identical queries must match.

## 基线复现 / Baseline replay

仅将该分支的新增回归测试复制到临时基线目录，业务代码保持基线版本。请先按[环境说明](../VERIFICATION.md)准备，再从 `doc` 根目录运行。

Copy only the new regression test to a temporary export of the base. The application code stays at the base revision. Prepare the [environment](../VERIFICATION.md) and run from the `doc` checkout.

```bash
python docs/bugfixes/repro/with_services.py B41 --stage base
```

实际失败用例及 pytest 摘要如下。复现脚本核对这些失败项，符合预期时自身返回成功。

The following test IDs failed on the base. The wrapper succeeds when pytest reproduces this failure set.

```text
test/cpu_only/test_duplicate_sql_columns.py::test_duplicate_labels_retain_all_values_and_multiplicity[sqlite]
test/cpu_only/test_duplicate_sql_columns.py::test_duplicate_labels_retain_all_values_and_multiplicity[sqlite-vec]
2 failed in 0.37s
```
