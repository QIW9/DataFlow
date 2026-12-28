# B19 · 识别普通列布局中的代码语言

**Respect the language column for flat code samples**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b19-code-language`](https://github.com/QIW9/DataFlow/tree/fix/b19-code-language) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [11f96ac](https://github.com/QIW9/DataFlow/commit/11f96ac28336a096b32cf80802c24b5c31096d81) · `11f96ac28336a096b32cf80802c24b5c31096d81` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...11f96ac28336a096b32cf80802c24b5c31096d81) |

## 修复说明

非字典输入的语言原先固定为 unknown。让评分和过滤流程读取同一行的语言，嵌套记录优先使用其内部语言。

### 验证与兼容性

对 `lines`、`custom`、`sample` 三种表示检查分数为 0、1，仅保留 HTML。嵌套用例还设置了与内部值冲突的外层语言。

## What changed and why

Non-mapping inputs always used unknown as their language. Read the row's language in evaluation and filtering, giving the language inside a nested record priority.

### Verification and compatibility

Verified scores 0 and 1 and only HTML surviving for `lines`, `custom` and `sample`. The nested test also supplied a conflicting outer language.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · pandas 2.3.3 · local JSONL

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `2 failed, 1 passed in 1.12s` |
| 修复及相关测试 / Fix and related checks | `3 passed in 1.09s` |

从 `doc` 根目录运行以下命令，可复现故障并验证修复。两次运行的测试范围可在[清单](../repro/cases.json)中按 `B19` 核对。

Run from the `doc` checkout to reproduce and verify. Look up `B19` in the [manifest](../repro/cases.json) for the exact tests on each side.

```bash
python docs/bugfixes/repro/with_services.py B19
```

以下为修复分支的 pytest 命令，需先配置上述环境和相应服务。 / The underlying command runs on the fix with the listed environment and services active.

```bash
python -B -m pytest -q -ra --tb=short -p no:cacheprovider test/cpu_only/test_code_language.py
```

## 变更文件 / Changed files

- [`dataflow/operators/code/eval/code_length_sample_evaluator.py`](https://github.com/QIW9/DataFlow/blob/11f96ac28336a096b32cf80802c24b5c31096d81/dataflow/operators/code/eval/code_length_sample_evaluator.py)
- [`test/cpu_only/test_code_language.py`](https://github.com/QIW9/DataFlow/blob/11f96ac28336a096b32cf80802c24b5c31096d81/test/cpu_only/test_code_language.py)
