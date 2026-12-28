# B24 · 保留 CCNet 多字段去重的值边界

**Preserve field boundaries in CCNet keys**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b24-ccnet-fields`](https://github.com/QIW9/DataFlow/tree/fix/b24-ccnet-fields) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [c295b89](https://github.com/QIW9/DataFlow/commit/c295b89311285cd71b3c01de82b1ff8f8dc3d2e8) · `c295b89311285cd71b3c01de82b1ff8f8dc3d2e8` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...c295b89311285cd71b3c01de82b1ff8f8dc3d2e8) |

## 修复说明

原分隔符可以出现在字段内容中。将多字段输入按请求顺序编码为 JSON 数组，保留值边界。

### 验证与兼容性

回读四行输入的结果，保留 ID 0、1。多字段的去重键格式发生变化，单字段路径保持原逻辑。

## What changed and why

The delimiter could occur inside field values. Encode multiple inputs as a JSON array in requested key order so each value retains its boundary.

### Verification and compatibility

Reopening the output from four inputs produced IDs 0 and 1. The multi-field key encoding changes. Single-field processing keeps its existing behavior.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · pandas 2.3.3 · local JSONL

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `1 failed in 1.04s` |
| 修复及相关测试 / Fix and related checks | `39 passed, 1 warning in 2.12s` |

从 `doc` 根目录运行以下命令，可复现故障并验证修复。两次运行的测试范围可在[清单](../repro/cases.json)中按 `B24` 核对。

Run from the `doc` checkout to reproduce and verify. Look up `B24` in the [manifest](../repro/cases.json) for the exact tests on each side.

```bash
python docs/bugfixes/repro/with_services.py B24
```

以下为修复分支的 pytest 命令，需先配置上述环境和相应服务。 / The underlying command runs on the fix with the listed environment and services active.

```bash
python -B -m pytest -q -ra --tb=short -p no:cacheprovider test/cpu_only/test_ccnet_fields.py test/cpu_only/test_dedup_single_input_keys.py test/cpu_only/test_hash_dedup_field_boundaries.py
```

## 变更文件 / Changed files

- [`dataflow/operators/text_pt/filter/ccnet_deduplicate_filter.py`](https://github.com/QIW9/DataFlow/blob/c295b89311285cd71b3c01de82b1ff8f8dc3d2e8/dataflow/operators/text_pt/filter/ccnet_deduplicate_filter.py)
- [`test/cpu_only/test_ccnet_fields.py`](https://github.com/QIW9/DataFlow/blob/c295b89311285cd71b3c01de82b1ff8f8dc3d2e8/test/cpu_only/test_ccnet_fields.py)
