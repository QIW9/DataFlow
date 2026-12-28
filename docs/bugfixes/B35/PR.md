# B35 · 为每个生成器创建默认模板实例

**Instantiate the default format prompt**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b35-template-default`](https://github.com/QIW9/DataFlow/tree/fix/b35-template-default) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [dc1a504](https://github.com/QIW9/DataFlow/commit/dc1a504fb01863c88eb49967028b2e8c949114aa) · `dc1a504fb01863c88eb49967028b2e8c949114aa` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...dc1a504fb01863c88eb49967028b2e8c949114aa) |

## 修复说明

默认参数传入模板类，而类型校验要求实例。省略参数时在构造器内创建独立的 `FormatStrPrompt` 实例。

### 验证与兼容性

分别执行默认和显式模板，两次真实请求正文均为 world，输出等于各自回复。另断言两个默认实例互不共享，并通过项目的算子注册签名检查。

## What changed and why

The default supplied a class to a validator expecting an instance. Instantiate a fresh `FormatStrPrompt` in the constructor when the argument is omitted.

### Verification and compatibility

Ran the default and explicit variants. Both requests contained world and both stored their own replies. Confirmed separate default instances and passed the operator registration signature checks.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · Qwen2.5-0.5B-Instruct · Transformers 4.57.6 · loopback HTTP

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `2 failed in 14.69s` |
| 修复及相关测试 / Fix and related checks | `5 passed, 19 warnings in 21.32s` |

从 `doc` 根目录运行以下命令，可复现故障并验证修复。两次运行的测试范围可在[清单](../repro/cases.json)中按 `B35` 核对。

Run from the `doc` checkout to reproduce and verify. Look up `B35` in the [manifest](../repro/cases.json) for the exact tests on each side.

```bash
python docs/bugfixes/repro/with_services.py B35
```

以下为修复分支的 pytest 命令，需先配置上述环境和相应服务。 / The underlying command runs on the fix with the listed environment and services active.

```bash
python -B -m pytest -q -ra --tb=short -p no:cacheprovider test/cpu_only/test_template_default.py test/cpu_only/test_register.py test/cpu_only/test_prompt_template_registry.py
```

## 变更文件 / Changed files

- [`dataflow/operators/core_text/generate/format_str_prompted_generator.py`](https://github.com/QIW9/DataFlow/blob/dc1a504fb01863c88eb49967028b2e8c949114aa/dataflow/operators/core_text/generate/format_str_prompted_generator.py)
- [`test/cpu_only/test_template_default.py`](https://github.com/QIW9/DataFlow/blob/dc1a504fb01863c88eb49967028b2e8c949114aa/test/cpu_only/test_template_default.py)
