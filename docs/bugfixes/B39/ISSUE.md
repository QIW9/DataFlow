# B39 · 稀疏记录写入成功，但数据库里是非法 JSON

**Sparse ClickHouse writes can store invalid JSON**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [PR 文稿 / PR draft](PR.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 优先级 / Priority | P1 |
| 复现基线 / Reproduced on | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 环境 / Environment | DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · ClickHouse 25.8.12.129 · clickhouse-driver 0.2.11 · Memory tables |
| 回归用例 / Regression | [`test/cpu_only/test_myscale_json.py`](https://github.com/QIW9/DataFlow/blob/a86c26383e38248892dd46f3c37b741cf62f82c0/test/cpu_only/test_myscale_json.py) |

## 复现步骤与实际结果

写入 `[{"id":1,"score":3},{"id":2}]`，接口报告两条成功。新连接查询 `isValidJSON(data)` 时，第二条含裸 `NaN`，校验返回 0。

### 预期结果

成功写入的每一行都应是合法 JSON。缺失分数应为 `null`，另一行仍为 3。

## Steps and observed behavior

Write `[{"id":1,"score":3},{"id":2}]`. The API reports two successful inserts. A separate connection finds bare `NaN` in row two and `isValidJSON(data)` returns 0.

### Expected behavior

Every successful row must be valid JSON. The missing score should be `null` and the other score should remain 3.

## 基线复现 / Baseline replay

仅将该分支的新增回归测试复制到临时基线目录，业务代码保持基线版本。请先按[环境说明](../VERIFICATION.md)准备，再从 `doc` 根目录运行。

Copy only the new regression test to a temporary export of the base. The application code stays at the base revision. Prepare the [environment](../VERIFICATION.md) and run from the `doc` checkout.

```bash
python docs/bugfixes/repro/with_services.py B39 --stage base
```

实际失败用例及 pytest 摘要如下。复现脚本核对这些失败项，符合预期时自身返回成功。

The following test IDs failed on the base. The wrapper succeeds when pytest reproduces this failure set.

```text
test/cpu_only/test_myscale_json.py::test_all_persisted_records_are_valid_json[sparse]
test/cpu_only/test_myscale_json.py::test_all_persisted_records_are_valid_json[nested]
test/cpu_only/test_myscale_json.py::test_all_persisted_records_are_valid_json[dataframe]
3 failed in 1.16s
```
