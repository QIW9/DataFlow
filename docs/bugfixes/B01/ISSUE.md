# B01 · 切换数据库后仍读写首个数据库

**Reads and writes stay on the first ClickHouse database**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [PR 文稿 / PR draft](PR.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 优先级 / Priority | P0 |
| 复现基线 / Reproduced on | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 环境 / Environment | DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · ClickHouse 25.8.12.129 · clickhouse-driver 0.2.11 · Memory tables |
| 回归用例 / Regression | [`test/cpu_only/test_myscale_pool.py`](https://github.com/QIW9/DataFlow/blob/5f703425a194e0690c0212f41ced280f8ec13746/test/cpu_only/test_myscale_pool.py) |

## 复现步骤与实际结果

在同一进程给两个库各建一张 `items` 表，分别写入 APPLE 和 PEAR。依次构造两个 `MyScaleDBStorage`，只对第二个执行 `LowercaseRefiner`。第二次读取仍返回第一库的值，结果也写回第一库。反转顺序后仍命中最先打开的库。

### 预期结果

第二个实例只读写指定的第二库，第一库的输出行数保持为零。

## Steps and observed behavior

Create an `items` table in each of two databases and seed them with APPLE and PEAR. Construct both `MyScaleDBStorage` instances in one process and run `LowercaseRefiner` on the second. The second read and the output both use the first database, even when the order is reversed.

### Expected behavior

The second instance must use its own database for both operations and leave the first database with zero output rows.

## 基线复现 / Baseline replay

仅将该分支的新增回归测试复制到临时基线目录，业务代码保持基线版本。请先按[环境说明](../VERIFICATION.md)准备，再从 `doc` 根目录运行。

Copy only the new regression test to a temporary export of the base. The application code stays at the base revision. Prepare the [environment](../VERIFICATION.md) and run from the `doc` checkout.

```bash
python docs/bugfixes/repro/with_services.py B01 --stage base
```

实际失败用例及 pytest 摘要如下。复现脚本核对这些失败项，符合预期时自身返回成功。

The following test IDs failed on the base. The wrapper succeeds when pytest reproduces this failure set.

```text
test/cpu_only/test_myscale_pool.py::test_databases_do_not_share_session_state[False]
test/cpu_only/test_myscale_pool.py::test_databases_do_not_share_session_state[True]
2 failed in 1.13s
```
