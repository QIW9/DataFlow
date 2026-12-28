# B47 · 将生成的扩展子包纳入 wheel

**Include generated operators and prompts in wheels**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b47-extension-wheel`](https://github.com/QIW9/DataFlow/tree/fix/b47-extension-wheel) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [82a31e6](https://github.com/QIW9/DataFlow/commit/82a31e6f4fcaa9e5695cceaa01e9f681a06eb5fd) · `82a31e6f4fcaa9e5695cceaa01e9f681a06eb5fd` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...82a31e6f4fcaa9e5695cceaa01e9f681a06eb5fd) |

## 修复说明

脚手架只把主包加入 setuptools 清单。使用包发现规则包含主包和子包，并启用命名空间目录发现。

### 验证与兼容性

实际调用 uv 构建并安装到独立目录，检查归档内三类 Python 文件并运行注册测试。已经生成的旧扩展需要同步其打包配置。

## What changed and why

The scaffold listed only the top-level package. Discover the package and all matching subpackages, including namespace directories.

### Verification and compatibility

Used uv to build and install into a separate directory, inspected all three kinds of Python files in the archive and ran the registration test. Previously generated projects need the same packaging configuration update.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · uv 0.14.0 · setuptools · local wheel install

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `1 failed in 3.57s` |
| 修复及相关测试 / Fix and related checks | `1 passed in 4.11s` |

从 `doc` 根目录运行以下命令，可复现故障并验证修复。两次运行的测试范围可在[清单](../repro/cases.json)中按 `B47` 核对。

Run from the `doc` checkout to reproduce and verify. Look up `B47` in the [manifest](../repro/cases.json) for the exact tests on each side.

```bash
python docs/bugfixes/repro/with_services.py B47
```

以下为修复分支的 pytest 命令，需先配置上述环境和相应服务。 / The underlying command runs on the fix with the listed environment and services active.

```bash
python -B -m pytest -q -ra --tb=short -p no:cacheprovider test/cpu_only/test_extension_wheel.py
```

## 变更文件 / Changed files

- [`dataflow/statics/scaffold/{{cookiecutter.repo_name}}/pyproject.toml`](https://github.com/QIW9/DataFlow/blob/82a31e6f4fcaa9e5695cceaa01e9f681a06eb5fd/dataflow/statics/scaffold/%7B%7Bcookiecutter.repo_name%7D%7D/pyproject.toml)
- [`test/cpu_only/test_extension_wheel.py`](https://github.com/QIW9/DataFlow/blob/82a31e6f4fcaa9e5695cceaa01e9f681a06eb5fd/test/cpu_only/test_extension_wheel.py)
