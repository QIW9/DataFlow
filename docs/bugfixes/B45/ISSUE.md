# B45 · SQL 列中一条空值使两个过滤器整批中止

**A missing SQL cell aborts two filters for the entire batch**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [PR 文稿 / PR draft](PR.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 优先级 / Priority | P2 |
| 复现基线 / Reproduced on | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 环境 / Environment | DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · SQLite 3.42.0 · local files |
| 回归用例 / Regression | [`test/cpu_only/test_null_sql.py`](https://github.com/QIW9/DataFlow/blob/621e8cee7087bc3e5872c65060167088a59e7532/test/cpu_only/test_null_sql.py) |

## 复现步骤与实际结果

在两条正常查询之间插入 `null`。`SQLExecutionFilter` 与 `SQLExecutabilityFilter` 均在预处理时把非字符串传入正则，整批没有输出。

### 预期结果

剔除无效 SQL 所在行，其他合法查询应按输入顺序保留。

## Steps and observed behavior

Place `null` between two valid queries. Both `SQLExecutionFilter` and `SQLExecutabilityFilter` pass a non-string to preprocessing and abort the batch before producing any output.

### Expected behavior

Drop the invalid SQL row and retain valid queries in input order.

## 基线复现 / Baseline replay

仅将该分支的新增回归测试复制到临时基线目录，业务代码保持基线版本。请先按[环境说明](../VERIFICATION.md)准备，再从 `doc` 根目录运行。

Copy only the new regression test to a temporary export of the base. The application code stays at the base revision. Prepare the [environment](../VERIFICATION.md) and run from the `doc` checkout.

```bash
python docs/bugfixes/repro/with_services.py B45 --stage base
```

实际失败用例及 pytest 摘要如下。复现脚本核对这些失败项，符合预期时自身返回成功。

The following test IDs failed on the base. The wrapper succeeds when pytest reproduces this failure set.

```text
test/cpu_only/test_null_sql.py::test_bad_sql_cell_does_not_abort_valid_rows[None-SQLExecutionFilter]
test/cpu_only/test_null_sql.py::test_bad_sql_cell_does_not_abort_valid_rows[None-SQLExecutabilityFilter]
test/cpu_only/test_null_sql.py::test_bad_sql_cell_does_not_abort_valid_rows[12-SQLExecutionFilter]
test/cpu_only/test_null_sql.py::test_bad_sql_cell_does_not_abort_valid_rows[12-SQLExecutabilityFilter]
4 failed, 4 passed in 3.52s
```
