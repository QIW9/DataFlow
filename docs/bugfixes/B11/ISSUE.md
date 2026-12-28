# B11 · LazyFileStorage 后一步改动了上一步缓存

**LazyFileStorage lets later operations mutate earlier snapshots**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [PR 文稿 / PR draft](PR.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 优先级 / Priority | P1 |
| 复现基线 / Reproduced on | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 环境 / Environment | DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · pandas 2.3.3 · NumPy 1.26.4 · local filesystem |
| 回归用例 / Regression | [`test/cpu_only/test_lazy_snapshots.py`](https://github.com/QIW9/DataFlow/blob/4fefb73ce6ffdd6f2a4d494df46cc4402d7e01aa/test/cpu_only/test_lazy_snapshots.py) |

## 复现步骤与实际结果

启用 `flush_all_steps`，对 `HELLO   WORLD` 先转小写再合并空格，最后刷盘。两个文件都只剩一个空格，回读第 0 步也已变成小写。修改读取结果中的嵌套标签也会改变缓存。

### 预期结果

源缓存应保持大写，第一步保留三个空格，只有第二步合并为空格。嵌套对象也应隔离。

## Steps and observed behavior

Enable `flush_all_steps`, lowercase `HELLO   WORLD`, collapse spaces and flush. Both files contain just one space and step zero is already lowercase in memory. Editing a nested label in a returned frame also alters the cache.

### Expected behavior

The original buffer must stay uppercase. Step one must retain all three spaces and only step two should collapse them. Nested objects must be isolated too.

## 基线复现 / Baseline replay

仅将该分支的新增回归测试复制到临时基线目录，业务代码保持基线版本。请先按[环境说明](../VERIFICATION.md)准备，再从 `doc` 根目录运行。

Copy only the new regression test to a temporary export of the base. The application code stays at the base revision. Prepare the [environment](../VERIFICATION.md) and run from the `doc` checkout.

```bash
python docs/bugfixes/repro/with_services.py B11 --stage base
```

实际失败用例及 pytest 摘要如下。复现脚本核对这些失败项，符合预期时自身返回成功。

The following test IDs failed on the base. The wrapper succeeds when pytest reproduces this failure set.

```text
test/cpu_only/test_lazy_snapshots.py::test_each_lazy_step_keeps_its_own_snapshot
test/cpu_only/test_lazy_snapshots.py::test_mutating_a_nested_read_does_not_change_cache
2 failed in 0.99s
```
