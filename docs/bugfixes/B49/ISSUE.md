# B49 · 发行包中的 Text2SQL CPU 示例在构造阶段失败

**The initialized Text2SQL CPU example fails during construction**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [PR 文稿 / PR draft](PR.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 优先级 / Priority | P2 |
| 复现基线 / Reproduced on | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 环境 / Environment | DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · SQLite 3.42.0 · local files |
| 回归用例 / Regression | [`test/cpu_only/test_text2sql_example.py`](https://github.com/QIW9/DataFlow/blob/f2f937bd0bc647296925199261dac042463ef765/test/cpu_only/test_text2sql_example.py) |

## 复现步骤与实际结果

执行 `dataflow init`，准备本地 SQLite 库和两条查询。创建 `Text2SQL_CPUPipeline` 时抛出 `unexpected keyword argument 'logger'`，尚未执行第一步。

### 预期结果

初始化产生的示例应能直接完成查询过滤、提示生成和组件分类。

## Steps and observed behavior

Run `dataflow init`, prepare a local SQLite database and two queries, then construct `Text2SQL_CPUPipeline`. It fails with `unexpected keyword argument 'logger'` before the first step.

### Expected behavior

The initialized example should complete query filtering, prompt generation and component classification without hand edits.

## 基线复现 / Baseline replay

仅将该分支的新增回归测试复制到临时基线目录，业务代码保持基线版本。请先按[环境说明](../VERIFICATION.md)准备，再从 `doc` 根目录运行。

Copy only the new regression test to a temporary export of the base. The application code stays at the base revision. Prepare the [environment](../VERIFICATION.md) and run from the `doc` checkout.

```bash
python docs/bugfixes/repro/with_services.py B49 --stage base
```

实际失败用例及 pytest 摘要如下。复现脚本核对这些失败项，符合预期时自身返回成功。

The following test IDs failed on the base. The wrapper succeeds when pytest reproduces this failure set.

```text
test/cpu_only/test_text2sql_example.py::test_initialized_text2sql_example_uses_local_sqlite
1 failed in 6.46s
```
