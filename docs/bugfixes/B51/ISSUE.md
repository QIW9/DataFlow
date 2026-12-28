# B51 · init 帮助列出的选项成功退出却未初始化

**Advertised init options succeed without copying files**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [PR 文稿 / PR draft](PR.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 优先级 / Priority | P2 |
| 复现基线 / Reproduced on | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 环境 / Environment | DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · CLI · separate empty directories |
| 回归用例 / Regression | [`test/cpu_only/test_init_subcommands.py`](https://github.com/QIW9/DataFlow/blob/86f9ce2f2270b670c54413a2b46e58866123fab1/test/cpu_only/test_init_subcommands.py) |

## 复现步骤与实际结果

在独立空目录运行 `dataflow init --sub reasoning`、`--sub all` 和 `--sub base`。前两种打印初始化信息、返回 0 却没有文件，未知选项值也可能静默成功。

### 预期结果

帮助中列出的选项都应创建对应内容，未知值应非零退出且不留下文件。

## Steps and observed behavior

Run `dataflow init --sub reasoning`, `--sub all` and `--sub base` in separate empty directories. The first two print initialization messages and exit successfully with no files. Unknown values may also appear successful.

### Expected behavior

Each advertised option must create its expected files. An unknown value must fail without writing files.

## 基线复现 / Baseline replay

仅将该分支的新增回归测试复制到临时基线目录，业务代码保持基线版本。请先按[环境说明](../VERIFICATION.md)准备，再从 `doc` 根目录运行。

Copy only the new regression test to a temporary export of the base. The application code stays at the base revision. Prepare the [environment](../VERIFICATION.md) and run from the `doc` checkout.

```bash
python docs/bugfixes/repro/with_services.py B51 --stage base
```

实际失败用例及 pytest 摘要如下。复现脚本核对这些失败项，符合预期时自身返回成功。

The following test IDs failed on the base. The wrapper succeeds when pytest reproduces this failure set.

```text
test/cpu_only/test_init_subcommands.py::test_cli_initializes_advertised_templates[all]
test/cpu_only/test_init_subcommands.py::test_cli_initializes_advertised_templates[reasoning]
test/cpu_only/test_init_subcommands.py::test_cli_initializes_advertised_templates[typo]
3 failed, 1 passed in 9.90s
```
