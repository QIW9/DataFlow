# B51 · 实现初始化模板选项并拒绝未知值

**Make init options match the supported templates**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b51-init-subcommands`](https://github.com/QIW9/DataFlow/tree/fix/b51-init-subcommands) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [86f9ce2](https://github.com/QIW9/DataFlow/commit/86f9ce2f2270b670c54413a2b46e58866123fab1) · `86f9ce2f2270b670c54413a2b46e58866123fab1` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...86f9ce2f2270b670c54413a2b46e58866123fab1) |

## 修复说明

实现之前只处理 base。让 all 使用现有完整模板，将 reasoning 限定为推理脚本及对应示例数据，在 CLI 和直接函数入口拒绝未知值。

### 验证与兼容性

在四个独立目录检查返回码和实际产物。base、all 有 Text2SQL，reasoning 有 CPU 与 API 推理脚本和数据且不含 Text2SQL，typo 目录保持空。当前 all 与 base 相同。

## What changed and why

The implementation only handled base. Make all select the current full template, copy reasoning scripts and their example data for reasoning, and reject unknown values in both CLI and direct calls.

### Verification and compatibility

Checked exit codes and artifacts in four separate directories. Base and all included Text2SQL, reasoning included CPU and API reasoning scripts with data and excluded Text2SQL, and typo left its directory empty. All currently matches base.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · CLI · separate empty directories

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `3 failed, 1 passed in 9.90s` |
| 修复及相关测试 / Fix and related checks | `16 passed in 12.68s` |

从 `doc` 根目录运行以下命令，可复现故障并验证修复。两次运行的测试范围可在[清单](../repro/cases.json)中按 `B51` 核对。

Run from the `doc` checkout to reproduce and verify. Look up `B51` in the [manifest](../repro/cases.json) for the exact tests on each side.

```bash
python docs/bugfixes/repro/with_services.py B51
```

以下为修复分支的 pytest 命令，需先配置上述环境和相应服务。 / The underlying command runs on the fix with the listed environment and services active.

```bash
python -B -m pytest -q -ra --tb=short -p no:cacheprovider test/cpu_only/test_init_subcommands.py test/cpu_only/test_cli_helper_failure_exit.py
```

## 变更文件 / Changed files

- [`dataflow/cli.py`](https://github.com/QIW9/DataFlow/blob/86f9ce2f2270b670c54413a2b46e58866123fab1/dataflow/cli.py)
- [`dataflow/cli_funcs/cli_init.py`](https://github.com/QIW9/DataFlow/blob/86f9ce2f2270b670c54413a2b46e58866123fab1/dataflow/cli_funcs/cli_init.py)
- [`test/cpu_only/test_init_subcommands.py`](https://github.com/QIW9/DataFlow/blob/86f9ce2f2270b670c54413a2b46e58866123fab1/test/cpu_only/test_init_subcommands.py)
