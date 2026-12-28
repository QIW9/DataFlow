# B54 · 补齐模板测试参数并纳入 CPU 回归

**Supply the required middle argument and run cases on CPU**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b54-prompt-tests`](https://github.com/QIW9/DataFlow/tree/fix/b54-prompt-tests) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [236bd5a](https://github.com/QIW9/DataFlow/commit/236bd5a97dc36797ce9fb34c6336cebb697602bf) · `236bd5a97dc36797ce9fb34c6336cebb697602bf` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...236bd5a97dc36797ce9fb34c6336cebb697602bf) |

## 修复说明

仅在 `OpMiddle` 的关键字测试中补齐 `x`，对拒绝用例核对实际错误消息，添加模块级 CPU 标记。生产装饰器不变。

### 验证与兼容性

目标模块与三份相关测试合计 59 项通过。相同文件使用 `cpu or api` 选择时通过 56 项，另外 3 项未被选中。

## What changed and why

Supply `x` for keyword cases involving `OpMiddle`, assert the specific rejection message and add the module-level CPU marker. The production decorator is unchanged.

### Verification and compatibility

The module and three related files passed 59 tests. Applying `cpu or api` to those files selected 56 passing tests and deselected the remaining three.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · pytest 9.2.0 · cpu or api

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `4 failed, 55 passed in 1.04s` |
| 修复及相关测试 / Fix and related checks | `59 passed in 0.98s` |

从 `doc` 根目录运行以下命令，可复现故障并验证修复。两次运行的测试范围可在[清单](../repro/cases.json)中按 `B54` 核对。

Run from the `doc` checkout to reproduce and verify. Look up `B54` in the [manifest](../repro/cases.json) for the exact tests on each side.

```bash
python docs/bugfixes/repro/with_services.py B54
```

以下为修复分支的 pytest 命令，需先配置上述环境和相应服务。 / The underlying command runs on the fix with the listed environment and services active.

```bash
python -B -m pytest -q -ra --tb=short -p no:cacheprovider test/cpu_only/test_prompt_restrict.py test/test_copy.py test/test_copy_weak_ref.py test/test_dataframe_col.py
```

## 变更文件 / Changed files

- [`test/cpu_only/test_prompt_restrict.py`](https://github.com/QIW9/DataFlow/blob/236bd5a97dc36797ce9fb34c6336cebb697602bf/test/cpu_only/test_prompt_restrict.py)
