# B50 · 修正中英文快速入门里的存储对象

**Use the local storage variable in both quick starts**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b50-readme-storage`](https://github.com/QIW9/DataFlow/tree/fix/b50-readme-storage) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [81425c5](https://github.com/QIW9/DataFlow/commit/81425c5be2b940aeb6567943664dd95169c8e5df) · `81425c5be2b940aeb6567943664dd95169c8e5df` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...81425c5be2b940aeb6567943664dd95169c8e5df) |

## 修复说明

示例位于模块顶层，没有实例变量 `self`。两份文档同步改成 `storage=storage.step()`。

### 验证与兼容性

直接执行文档代码，仅替换服务地址。两份示例都使用本地 Qwen 各处理两题，回读原题顺序和两条非空 `solution`。未评价数学答案的正确性。

## What changed and why

There is no `self` in the standalone snippet. Use `storage=storage.step()` in both language versions.

### Verification and compatibility

Executed the extracted code with only the endpoint replaced. Local Qwen processed two questions for each language. Verified order and nonempty `solution` fields. Mathematical correctness was outside this check.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · Qwen2.5-0.5B-Instruct · Transformers 4.57.6 · loopback HTTP

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `2 failed in 37.29s` |
| 修复及相关测试 / Fix and related checks | `2 passed in 42.28s` |

从 `doc` 根目录运行以下命令，可复现故障并验证修复。两次运行的测试范围可在[清单](../repro/cases.json)中按 `B50` 核对。

Run from the `doc` checkout to reproduce and verify. Look up `B50` in the [manifest](../repro/cases.json) for the exact tests on each side.

```bash
python docs/bugfixes/repro/with_services.py B50
```

以下为修复分支的 pytest 命令，需先配置上述环境和相应服务。 / The underlying command runs on the fix with the listed environment and services active.

```bash
python -B -m pytest -q -ra --tb=short -p no:cacheprovider test/cpu_only/test_readme_storage.py
```

## 变更文件 / Changed files

- [`README-zh.md`](https://github.com/QIW9/DataFlow/blob/81425c5be2b940aeb6567943664dd95169c8e5df/README-zh.md)
- [`README.md`](https://github.com/QIW9/DataFlow/blob/81425c5be2b940aeb6567943664dd95169c8e5df/README.md)
- [`test/cpu_only/test_readme_storage.py`](https://github.com/QIW9/DataFlow/blob/81425c5be2b940aeb6567943664dd95169c8e5df/test/cpu_only/test_readme_storage.py)
