# B22 · 按位置比对生成答案与参考答案

**Compare answers by position on non-default indexes**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b22-truth-index`](https://github.com/QIW9/DataFlow/tree/fix/b22-truth-index) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [d2525cf](https://github.com/QIW9/DataFlow/commit/d2525cf454301a1f6fe6b6b866d062a7f97b5882) · `d2525cf454301a1f6fe6b6b866d062a7f97b5882` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...d2525cf454301a1f6fe6b6b866d062a7f97b5882) |

## 修复说明

位置整数被用作 Series 标签。将生成答案与标准答案逐对遍历，使用位置选出通过记录。

### 验证与兼容性

正常、稀疏、反向、重复四种索引均回读到同一条正确记录。测试使用精确比较模式。

## What changed and why

The comparison treated positional integers as Series labels. Iterate the generated and reference answers together and select matches by position.

### Verification and compatibility

Default, sparse, reversed and duplicate indexes all yielded the same correct record in exact-match mode.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · PyArrow 20.0.0 · pandas 2.3.3 · Parquet

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `3 failed, 1 passed, 2 warnings in 2.65s` |
| 修复及相关测试 / Fix and related checks | `8 passed, 2 warnings in 2.37s` |

从 `doc` 根目录运行以下命令，可复现故障并验证修复。两次运行的测试范围可在[清单](../repro/cases.json)中按 `B22` 核对。

Run from the `doc` checkout to reproduce and verify. Look up `B22` in the [manifest](../repro/cases.json) for the exact tests on each side.

```bash
python docs/bugfixes/repro/with_services.py B22
```

以下为修复分支的 pytest 命令，需先配置上述环境和相应服务。 / The underlying command runs on the fix with the listed environment and services active.

```bash
python -B -m pytest -q -ra --tb=short -p no:cacheprovider test/cpu_only/test_truth_index.py test/cpu_only/test_reasoning_answer_pipeline_root_filter.py
```

## 变更文件 / Changed files

- [`dataflow/operators/reasoning/filter/reasoning_answer_groundtruth_filter.py`](https://github.com/QIW9/DataFlow/blob/d2525cf454301a1f6fe6b6b866d062a7f97b5882/dataflow/operators/reasoning/filter/reasoning_answer_groundtruth_filter.py)
- [`test/cpu_only/test_truth_index.py`](https://github.com/QIW9/DataFlow/blob/d2525cf454301a1f6fe6b6b866d062a7f97b5882/test/cpu_only/test_truth_index.py)
