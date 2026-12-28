# B20 · 校验数学答案框的内容与括号

**Enforce balanced boxed answer formatting**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b20-boxed-answer`](https://github.com/QIW9/DataFlow/tree/fix/b20-boxed-answer) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [19a71b7](https://github.com/QIW9/DataFlow/commit/19a71b7ee9774e84e495211d7f45c0f520c1da1f) · `19a71b7ee9774e84e495211d7f45c0f520c1da1f` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...19a71b7ee9774e84e495211d7f45c0f520c1da1f) |

## 修复说明

验证函数固定返回真。检查值类型和最后一个标记，扫描括号深度，跳过转义字符，再用布尔掩码筛选记录。

### 验证与兼容性

十条样本在正常和非连续含重复索引下均只留下普通数字框、嵌套分数及转义集合。筛选仅核对格式，数学正确性另行评估。

## What changed and why

The predicate always returned true. Validate the type and final marker, track brace depth, skip escaped characters and filter using a Boolean mask.

### Verification and compatibility

Ten inputs under default and irregular duplicate indexes kept only the simple box, nested fraction and escaped set. This filter checks formatting. Mathematical correctness requires a separate evaluator.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · PyArrow 20.0.0 · pandas 2.3.3 · Parquet

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `2 failed in 1.20s` |
| 修复及相关测试 / Fix and related checks | `6 passed, 2 warnings in 2.40s` |

从 `doc` 根目录运行以下命令，可复现故障并验证修复。两次运行的测试范围可在[清单](../repro/cases.json)中按 `B20` 核对。

Run from the `doc` checkout to reproduce and verify. Look up `B20` in the [manifest](../repro/cases.json) for the exact tests on each side.

```bash
python docs/bugfixes/repro/with_services.py B20
```

以下为修复分支的 pytest 命令，需先配置上述环境和相应服务。 / The underlying command runs on the fix with the listed environment and services active.

```bash
python -B -m pytest -q -ra --tb=short -p no:cacheprovider test/cpu_only/test_boxed_answer.py test/cpu_only/test_reasoning_answer_pipeline_root_filter.py
```

## 变更文件 / Changed files

- [`dataflow/operators/reasoning/filter/reasoning_answer_formatter_filter.py`](https://github.com/QIW9/DataFlow/blob/19a71b7ee9774e84e495211d7f45c0f520c1da1f/dataflow/operators/reasoning/filter/reasoning_answer_formatter_filter.py)
- [`test/cpu_only/test_boxed_answer.py`](https://github.com/QIW9/DataFlow/blob/19a71b7ee9774e84e495211d7f45c0f520c1da1f/test/cpu_only/test_boxed_answer.py)
