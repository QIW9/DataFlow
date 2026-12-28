# B34 · 单次渲染模板并执行缺字段策略

**Render placeholders once and enforce missing-field policy**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b34-single-pass-template`](https://github.com/QIW9/DataFlow/tree/fix/b34-single-pass-template) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [6a4f3c6](https://github.com/QIW9/DataFlow/commit/6a4f3c6186db10952ada2b3e6001833be41d6a2f) · `6a4f3c6186db10952ada2b3e6001833be41d6a2f` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...6a4f3c6186db10952ada2b3e6001833be41d6a2f) |

## 修复说明

原逻辑只遍历已提供的键并执行多轮替换。预先提取原模板的命名字段，按策略处理未绑定名称和不存在的列，用一次替换回调完成渲染。

### 验证与兼容性

实查本机 HTTP 请求。严格模式零请求，空值模式只清除缺失内容，互含占位符的两个值均原样保留。另测 JSON 示例、重复字段和反斜杠。仅解析命名字段。

## What changed and why

The old loop knew only the supplied keys and made repeated replacements. Collect named fields from the original template, apply the policy to unbound names and absent columns and render in a single substitution.

### Verification and compatibility

Inspected local HTTP calls. Strict mode sent none, empty mode cleared the missing field, and two values containing each other's placeholders survived unchanged. Also checked JSON examples, repeated names and backslashes. Only named fields are interpreted.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · Qwen2.5-0.5B-Instruct · Transformers 4.57.6 · loopback HTTP

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `4 failed, 2 passed in 18.12s` |
| 修复及相关测试 / Fix and related checks | `6 passed in 18.41s` |

从 `doc` 根目录运行以下命令，可复现故障并验证修复。两次运行的测试范围可在[清单](../repro/cases.json)中按 `B34` 核对。

Run from the `doc` checkout to reproduce and verify. Look up `B34` in the [manifest](../repro/cases.json) for the exact tests on each side.

```bash
python docs/bugfixes/repro/with_services.py B34
```

以下为修复分支的 pytest 命令，需先配置上述环境和相应服务。 / The underlying command runs on the fix with the listed environment and services active.

```bash
python -B -m pytest -q -ra --tb=short -p no:cacheprovider test/cpu_only/test_single_pass_template.py test/cpu_only/test_prompt_template_registry.py
```

## 变更文件 / Changed files

- [`dataflow/operators/core_text/generate/format_str_prompted_generator.py`](https://github.com/QIW9/DataFlow/blob/6a4f3c6186db10952ada2b3e6001833be41d6a2f/dataflow/operators/core_text/generate/format_str_prompted_generator.py)
- [`dataflow/prompts/core_text.py`](https://github.com/QIW9/DataFlow/blob/6a4f3c6186db10952ada2b3e6001833be41d6a2f/dataflow/prompts/core_text.py)
- [`test/cpu_only/test_single_pass_template.py`](https://github.com/QIW9/DataFlow/blob/6a4f3c6186db10952ada2b3e6001833be41d6a2f/test/cpu_only/test_single_pass_template.py)
