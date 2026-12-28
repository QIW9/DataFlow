# B46 · 编译 Text2SQL 时允许省略可选证据

**Allow missing optional evidence during compilation**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b46-optional-evidence`](https://github.com/QIW9/DataFlow/tree/fix/b46-optional-evidence) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [4536417](https://github.com/QIW9/DataFlow/commit/4536417ba976e4f166ad637da32bc42e3ac0ebb6) · `4536417ba976e4f166ad637da32bc42e3ac0ebb6` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...4536417ba976e4f166ad637da32bc42e3ac0ebb6) |

## 修复说明

编译器将所有字符串字段参数都当作必需依赖。由算子标记 `input_evidence_key` 为可选，只在字段不存在时省略这条图依赖，保留已有字段和参数。

### 验证与兼容性

对有无 evidence 的同一真实 SQLite 库比较直接和编译输出，提示逐条一致。提供的证据进入提示，缺失 `question` 仍抛出异常。

## What changed and why

The compiler treated every string input parameter as required. Declare `input_evidence_key` optional on the operator and omit only absent optional graph edges while preserving present fields and arguments.

### Verification and compatibility

Compared direct and compiled prompts on one SQLite database with evidence present and absent. Outputs matched, supplied evidence appeared in the prompt and missing `question` still raised an error.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · SQLite 3.42.0 · local files

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `1 failed, 1 passed in 1.49s` |
| 修复及相关测试 / Fix and related checks | `18 passed in 1.39s` |

从 `doc` 根目录运行以下命令，可复现故障并验证修复。两次运行的测试范围可在[清单](../repro/cases.json)中按 `B46` 核对。

Run from the `doc` checkout to reproduce and verify. Look up `B46` in the [manifest](../repro/cases.json) for the exact tests on each side.

```bash
python docs/bugfixes/repro/with_services.py B46
```

以下为修复分支的 pytest 命令，需先配置上述环境和相应服务。 / The underlying command runs on the fix with the listed environment and services active.

```bash
python -B -m pytest -q -ra --tb=short -p no:cacheprovider test/cpu_only/test_optional_evidence.py test/cpu_only/test_text2sql_compare_missing_db.py test/cpu_only/test_pipeline_compile_lifecycle.py
```

## 变更文件 / Changed files

- [`dataflow/operators/text2sql/generate/text2sql_prompt_generator.py`](https://github.com/QIW9/DataFlow/blob/4536417ba976e4f166ad637da32bc42e3ac0ebb6/dataflow/operators/text2sql/generate/text2sql_prompt_generator.py)
- [`dataflow/pipeline/Pipeline.py`](https://github.com/QIW9/DataFlow/blob/4536417ba976e4f166ad637da32bc42e3ac0ebb6/dataflow/pipeline/Pipeline.py)
- [`test/cpu_only/test_optional_evidence.py`](https://github.com/QIW9/DataFlow/blob/4536417ba976e4f166ad637da32bc42e3ac0ebb6/test/cpu_only/test_optional_evidence.py)
