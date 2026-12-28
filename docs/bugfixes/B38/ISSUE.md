# B38 · MyScaleDBStorage 默认分页为负偏移

**Default ClickHouse pagination produces a negative offset**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [PR 文稿 / PR draft](PR.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 优先级 / Priority | P2 |
| 复现基线 / Reproduced on | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 环境 / Environment | DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · ClickHouse 25.8.12.129 · clickhouse-driver 0.2.11 · Memory tables |
| 回归用例 / Regression | [`test/cpu_only/test_myscale_pagination.py`](https://github.com/QIW9/DataFlow/blob/59f4864e561f9c1a7723a147af9b0ced1c039d16/test/cpu_only/test_myscale_pagination.py) |

## 复现步骤与实际结果

在临时 ClickHouse 表插入五条数据，使用 `MyScaleDBStorage` 默认参数读取。SQL 出现 `LIMIT 10000 OFFSET -10000`，服务端报 Code 440。只把页长改成 2 仍会得到负偏移。

### 预期结果

默认读取等价于显式第一页，页码与页长都应是正整数。

## Steps and observed behavior

Insert five records in a disposable ClickHouse table and read with default `MyScaleDBStorage` arguments. The query uses `LIMIT 10000 OFFSET -10000` and the server returns Code 440. Setting only the page size to 2 still gives a negative offset.

### Expected behavior

Default reading must match an explicit first page. Page number and page size must both be positive integers.

## 基线复现 / Baseline replay

仅将该分支的新增回归测试复制到临时基线目录，业务代码保持基线版本。请先按[环境说明](../VERIFICATION.md)准备，再从 `doc` 根目录运行。

Copy only the new regression test to a temporary export of the base. The application code stays at the base revision. Prepare the [environment](../VERIFICATION.md) and run from the `doc` checkout.

```bash
python docs/bugfixes/repro/with_services.py B38 --stage base
```

实际失败用例及 pytest 摘要如下。复现脚本核对这些失败项，符合预期时自身返回成功。

The following test IDs failed on the base. The wrapper succeeds when pytest reproduces this failure set.

```text
test/cpu_only/test_myscale_pagination.py::test_default_page_is_one
test/cpu_only/test_myscale_pagination.py::test_invalid_pagination_rejected_before_connecting[0-page_size]
test/cpu_only/test_myscale_pagination.py::test_invalid_pagination_rejected_before_connecting[0-page_num]
test/cpu_only/test_myscale_pagination.py::test_invalid_pagination_rejected_before_connecting[-1-page_size]
test/cpu_only/test_myscale_pagination.py::test_invalid_pagination_rejected_before_connecting[-1-page_num]
test/cpu_only/test_myscale_pagination.py::test_invalid_pagination_rejected_before_connecting[1.2-page_size]
test/cpu_only/test_myscale_pagination.py::test_invalid_pagination_rejected_before_connecting[1.2-page_num]
test/cpu_only/test_myscale_pagination.py::test_invalid_pagination_rejected_before_connecting[True-page_size]
test/cpu_only/test_myscale_pagination.py::test_invalid_pagination_rejected_before_connecting[True-page_num]
9 failed in 1.19s
```
