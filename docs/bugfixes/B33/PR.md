# B33 · 按用户区间筛选整数评分

**Evaluate custom numeric score ranges consistently**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b33-rating-domain`](https://github.com/QIW9/DataFlow/tree/fix/b33-rating-domain) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [b1cdae0](https://github.com/QIW9/DataFlow/commit/b1cdae081326b942747ebac691d126d63fdfd037) · `b1cdae081326b942747ebac691d126d63fdfd037` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...b1cdae081326b942747ebac691d126d63fdfd037) |

## 修复说明

评分解析器把范围固定为 1 到 5。改为解析去除首尾空白后的有符号整数字符串，不可解析时返回缺失值。过滤器再应用上下限。

### 验证与兼容性

实测 Qwen 返回的 4 与 7 均按配置被保留。另用可控响应验证 0、−2 和 10 的边界与无效回复。需要纯整数输出，带解释的句子会被拒绝。

## What changed and why

Parsing hard-coded the 1–5 scale. Accept a trimmed, optionally signed integer reply and return a missing value for invalid text. Apply both bounds in the filter.

### Verification and compatibility

Real Qwen scores 4 and 7 survived their respective ranges. Controlled responses also checked 0, −2, 10 and invalid text. Prompts should request integers only. Explanatory prose is rejected.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · Qwen2.5-0.5B-Instruct · Transformers 4.57.6 · loopback HTTP

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `2 failed, 1 passed in 14.76s` |
| 修复及相关测试 / Fix and related checks | `21 passed in 15.02s` |

从 `doc` 根目录运行以下命令，可复现故障并验证修复。两次运行的测试范围可在[清单](../repro/cases.json)中按 `B33` 核对。

Run from the `doc` checkout to reproduce and verify. Look up `B33` in the [manifest](../repro/cases.json) for the exact tests on each side.

```bash
python docs/bugfixes/repro/with_services.py B33
```

以下为修复分支的 pytest 命令，需先配置上述环境和相应服务。 / The underlying command runs on the fix with the listed environment and services active.

```bash
python -B -m pytest -q -ra --tb=short -p no:cacheprovider test/cpu_only/test_rating_domain.py test/cpu_only/test_core_text_empty_row_alignment.py
```

## 变更文件 / Changed files

- [`dataflow/operators/core_text/eval/prompted_eval.py`](https://github.com/QIW9/DataFlow/blob/b1cdae081326b942747ebac691d126d63fdfd037/dataflow/operators/core_text/eval/prompted_eval.py)
- [`dataflow/operators/core_text/filter/prompted_filter.py`](https://github.com/QIW9/DataFlow/blob/b1cdae081326b942747ebac691d126d63fdfd037/dataflow/operators/core_text/filter/prompted_filter.py)
- [`test/cpu_only/test_rating_domain.py`](https://github.com/QIW9/DataFlow/blob/b1cdae081326b942747ebac691d126d63fdfd037/test/cpu_only/test_rating_domain.py)
