# B40 · 连接池关闭后读抛出无关的 NameError

**Reusing a closed ClickHouse pool raises NameError**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [PR 文稿 / PR draft](PR.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 优先级 / Priority | P3 |
| 复现基线 / Reproduced on | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 环境 / Environment | DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · ClickHouse 25.8.12.129 · clickhouse-driver 0.2.11 · Memory tables |
| 回归用例 / Regression | [`test/cpu_only/test_closed_pool.py`](https://github.com/QIW9/DataFlow/blob/82165ecfd05399a6de04063be8d374ef867764bb/test/cpu_only/test_closed_pool.py) |

## 复现步骤与实际结果

在真实 ClickHouse 连接池完成读写，调用 `close()` 后从同一池实例再次申请连接。收到 `NameError: name 'ClickHousePoolError' is not defined`。

### 预期结果

已关闭实例应拒绝发放连接并抛出声明的连接池异常，便于调用方区分关闭与空结果。

## Steps and observed behavior

Read and write through a real ClickHouse pool, call `close()` and request a connection from the same instance. This raises `NameError: name 'ClickHousePoolError' is not defined`.

### Expected behavior

A closed instance must refuse connections and raise its declared pool error so callers can distinguish closure from an empty result.

## 基线复现 / Baseline replay

仅将该分支的新增回归测试复制到临时基线目录，业务代码保持基线版本。请先按[环境说明](../VERIFICATION.md)准备，再从 `doc` 根目录运行。

Copy only the new regression test to a temporary export of the base. The application code stays at the base revision. Prepare the [environment](../VERIFICATION.md) and run from the `doc` checkout.

```bash
python docs/bugfixes/repro/with_services.py B40 --stage base
```

实际失败用例及 pytest 摘要如下。复现脚本核对这些失败项，符合预期时自身返回成功。

The following test IDs failed on the base. The wrapper succeeds when pytest reproduces this failure set.

```text
test/cpu_only/test_closed_pool.py::test_closed_pool_raises_declared_error
1 failed in 1.17s
```
