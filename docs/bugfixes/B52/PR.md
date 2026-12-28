# B52 · 兼容环境报告重定向并正确报告 torchvision

**Support redirected environment reports and show torchvision correctly**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b52-env-diagnostics`](https://github.com/QIW9/DataFlow/tree/fix/b52-env-diagnostics) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [7cf0852](https://github.com/QIW9/DataFlow/commit/7cf085217a78c03bfd286d74bc3554bcf22a8922) · `7cf085217a78c03bfd286d74bc3554bcf22a8922` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...7cf085217a78c03bfd286d74bc3554bcf22a8922) |

## 修复说明

直接获取终端宽度不支持管道，版本字段重复读取 torch。使用默认宽度回退，从安装元数据读取 torchvision，并仅为 Git 子进程指定工作目录。

### 验证与兼容性

POSIX 伪终端与普通管道均成功并匹配安装元数据。未安装 torchvision 时报告未安装。伪终端测试仅在支持该接口的平台运行。

## What changed and why

Direct terminal-size calls failed on pipes and both fields read torch. Provide a width fallback, look up torchvision metadata and scope the Git working directory to the subprocess.

### Verification and compatibility

A POSIX pseudo-terminal and a regular pipe both succeeded and matched package metadata. The command also reports an absent torchvision installation explicitly. The pseudo-terminal check is platform-dependent.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · POSIX PTY · stdout pipe · torch 2.7.1+cpu · torchvision 0.22.1+cpu

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `2 failed in 4.92s` |
| 修复及相关测试 / Fix and related checks | `14 passed in 6.89s` |

从 `doc` 根目录运行以下命令，可复现故障并验证修复。两次运行的测试范围可在[清单](../repro/cases.json)中按 `B52` 核对。

Run from the `doc` checkout to reproduce and verify. Look up `B52` in the [manifest](../repro/cases.json) for the exact tests on each side.

```bash
python docs/bugfixes/repro/with_services.py B52
```

以下为修复分支的 pytest 命令，需先配置上述环境和相应服务。 / The underlying command runs on the fix with the listed environment and services active.

```bash
python -B -m pytest -q -ra --tb=short -p no:cacheprovider test/cpu_only/test_env_diagnostics.py test/cpu_only/test_cli_helper_failure_exit.py
```

## 变更文件 / Changed files

- [`dataflow/cli_funcs/cli_env.py`](https://github.com/QIW9/DataFlow/blob/7cf085217a78c03bfd286d74bc3554bcf22a8922/dataflow/cli_funcs/cli_env.py)
- [`test/cpu_only/test_env_diagnostics.py`](https://github.com/QIW9/DataFlow/blob/7cf085217a78c03bfd286d74bc3554bcf22a8922/test/cpu_only/test_env_diagnostics.py)
