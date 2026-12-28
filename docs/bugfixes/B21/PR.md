# B21 · 按父类别统计并返回两级分类映射

**Return a mapping for category statistics**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b21-category-counts`](https://github.com/QIW9/DataFlow/tree/fix/b21-category-counts) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [2c1de9f](https://github.com/QIW9/DataFlow/commit/2c1de9fef06c42283cd3044bebf9ad547b585732) · `2c1de9fef06c42283cd3044bebf9ad547b585732` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...2c1de9fef06c42283cd3044bebf9ad547b585732) |

## 修复说明

输出被初始化为列表却用字符串索引，二级类别还在全局计数。改为字典，分别累计一级名称和一、二级名称对。

### 验证与兼容性

默认字段名和自定义字段名都返回代数一级 2、对应二级 2、算术一级 1。该算子用返回值提供统计。

## What changed and why

A list was indexed with strings and secondary counts were global. Use a dictionary with separate counters for primary names and parent-topic pairs.

### Verification and compatibility

With both default and custom keys, the returned mapping contains two algebra samples, two matching topics and one arithmetic sample. The result is returned directly by the evaluator.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · pandas 2.3.3 · local JSONL

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `2 failed in 1.05s` |
| 修复及相关测试 / Fix and related checks | `10 passed in 1.02s` |

从 `doc` 根目录运行以下命令，可复现故障并验证修复。两次运行的测试范围可在[清单](../repro/cases.json)中按 `B21` 核对。

Run from the `doc` checkout to reproduce and verify. Look up `B21` in the [manifest](../repro/cases.json) for the exact tests on each side.

```bash
python docs/bugfixes/repro/with_services.py B21
```

以下为修复分支的 pytest 命令，需先配置上述环境和相应服务。 / The underlying command runs on the fix with the listed environment and services active.

```bash
python -B -m pytest -q -ra --tb=short -p no:cacheprovider test/cpu_only/test_category_counts.py test/cpu_only/test_category_fuzzy_match.py
```

## 变更文件 / Changed files

- [`dataflow/operators/reasoning/eval/reasoning_category_dataset_evaluator.py`](https://github.com/QIW9/DataFlow/blob/2c1de9fef06c42283cd3044bebf9ad547b585732/dataflow/operators/reasoning/eval/reasoning_category_dataset_evaluator.py)
- [`test/cpu_only/test_category_counts.py`](https://github.com/QIW9/DataFlow/blob/2c1de9fef06c42283cd3044bebf9ad547b585732/test/cpu_only/test_category_counts.py)
