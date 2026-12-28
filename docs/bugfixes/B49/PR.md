# B49 · 更新 Text2SQL CPU 示例使用的构造参数

**Construct the Text2SQL manager with supported options**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b49-text2sql-example`](https://github.com/QIW9/DataFlow/tree/fix/b49-text2sql-example) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [f2f937b](https://github.com/QIW9/DataFlow/commit/f2f937bd0bc647296925199261dac042463ef765) · `f2f937bd0bc647296925199261dac042463ef765` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...f2f937bd0bc647296925199261dac042463ef765) |

## 修复说明

示例调用与 `DatabaseManager` 的签名不同步。移除已不支持的 `logger`、`sql_execution_timeout`、`max_connections_per_db` 和 `max_workers` 构造参数。

### 验证与兼容性

真实建库并启动子进程执行初始化后的脚本，第三步文件保留两行，难度均为 easy，提示含 cars。示例使用当前管理器默认配置，旧并发与超时设置未延用。

## What changed and why

The example drifted from the `DatabaseManager` signature. Remove unsupported constructor arguments `logger`, `sql_execution_timeout`, `max_connections_per_db` and `max_workers`.

### Verification and compatibility

Created a real database and ran the initialized script in a child process. The third output contained two easy rows and both prompts referenced cars. The example uses the manager's current defaults. Legacy concurrency and timeout overrides were removed.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · SQLite 3.42.0 · local files

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `1 failed in 6.46s` |
| 修复及相关测试 / Fix and related checks | `2 passed in 5.59s` |

从 `doc` 根目录运行以下命令，可复现故障并验证修复。两次运行的测试范围可在[清单](../repro/cases.json)中按 `B49` 核对。

Run from the `doc` checkout to reproduce and verify. Look up `B49` in the [manifest](../repro/cases.json) for the exact tests on each side.

```bash
python docs/bugfixes/repro/with_services.py B49
```

以下为修复分支的 pytest 命令，需先配置上述环境和相应服务。 / The underlying command runs on the fix with the listed environment and services active.

```bash
python -B -m pytest -q -ra --tb=short -p no:cacheprovider test/cpu_only/test_text2sql_example.py test/cpu_only/test_text2sql_compare_missing_db.py
```

## 变更文件 / Changed files

- [`dataflow/statics/pipelines/cpu_pipelines/text2sql_pipeline.py`](https://github.com/QIW9/DataFlow/blob/f2f937bd0bc647296925199261dac042463ef765/dataflow/statics/pipelines/cpu_pipelines/text2sql_pipeline.py)
- [`test/cpu_only/test_text2sql_example.py`](https://github.com/QIW9/DataFlow/blob/f2f937bd0bc647296925199261dac042463ef765/test/cpu_only/test_text2sql_example.py)
