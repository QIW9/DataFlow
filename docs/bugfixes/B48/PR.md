# B48 · 对齐项目及依赖的 Python 版本下限

**Align the minimum Python version with dependencies**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b48-python-requires`](https://github.com/QIW9/DataFlow/tree/fix/b48-python-requires) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [d46ac67](https://github.com/QIW9/DataFlow/commit/d46ac67c55a96bf0d0e7e48dd94c5cd03817a1d9) · `d46ac67c55a96bf0d0e7e48dd94c5cd03817a1d9` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...d46ac67c55a96bf0d0e7e48dd94c5cd03817a1d9) |

## 修复说明

打包元数据与必需依赖不一致。将项目要求改为 `>=3.10, <4`，移除旧版本分类注释。

### 验证与兼容性

实际构建并读取 wheel 元数据，3.9.25 由项目自身明确拒绝。3.10.22、3.11.6、3.12.16、3.13.18 均安装成功，依赖检查、训练数据和对话数据示例均通过。未逐一验证其他版本。

## What changed and why

Align metadata with the required dependency by setting `>=3.10, <4` and removing obsolete classifier comments.

### Verification and compatibility

Built and inspected the wheel. The package itself rejected 3.9.25. Installation, dependency checks and both training and conversation preparation passed on 3.10.22, 3.11.6, 3.12.16 and 3.13.18. Other versions were outside this matrix.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · uv 0.14.0 · CPython 3.9.25 / 3.10.22 / 3.11.6 / 3.12.16 / 3.13.18

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `1 failed in 1.12s` |
| 修复及相关测试 / Fix and related checks | `1 passed in 1.19s` |

从 `doc` 根目录运行以下命令，可复现故障并验证修复。两次运行的测试范围可在[清单](../repro/cases.json)中按 `B48` 核对。

Run from the `doc` checkout to reproduce and verify. Look up `B48` in the [manifest](../repro/cases.json) for the exact tests on each side.

```bash
python docs/bugfixes/repro/with_services.py B48
```

以下为修复分支的 pytest 命令，需先配置上述环境和相应服务。 / The underlying command runs on the fix with the listed environment and services active.

```bash
python -B -m pytest -q -ra --tb=short -p no:cacheprovider test/cpu_only/test_python_requires.py
```

## 变更文件 / Changed files

- [`pyproject.toml`](https://github.com/QIW9/DataFlow/blob/d46ac67c55a96bf0d0e7e48dd94c5cd03817a1d9/pyproject.toml)
- [`test/cpu_only/test_python_requires.py`](https://github.com/QIW9/DataFlow/blob/d46ac67c55a96bf0d0e7e48dd94c5cd03817a1d9/test/cpu_only/test_python_requires.py)
