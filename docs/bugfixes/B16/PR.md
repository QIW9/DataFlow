# B16 · 在编译时检查序列形式的输入键

**Validate sequence-valued input keys at compile time**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b16-list-input-keys`](https://github.com/QIW9/DataFlow/tree/fix/b16-list-input-keys) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [d6707c7](https://github.com/QIW9/DataFlow/commit/d6707c7dd22e4813aff87c0dcd15cb221cb30295) · `d6707c7dd22e4813aff87c0dcd15cb221cb30295` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...d6707c7dd22e4813aff87c0dcd15cb221cb30295) |

## 修复说明

节点只登记字符串参数。对参数名以 `input_` 开始、以 `keys` 结束的列表或元组逐项登记，非字符串成员给出类型错误。

### 验证与兼容性

缺列测试在第一步写入前失败，目录中无步骤文件。将字段改为 `text` 和 `language` 后，编译与两步执行均完成。

## What changed and why

Nodes only registered scalar strings. Register each name in list or tuple parameters starting with `input_` and ending in `keys`. Raise a type error for non-string members.

### Verification and compatibility

The missing-column case failed before creating step one. A list containing `text` and `language` compiled and completed both stages.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · pandas 2.3.3 · local JSONL

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `1 failed in 0.98s` |
| 修复及相关测试 / Fix and related checks | `21 passed, 1 warning in 1.88s` |

从 `doc` 根目录运行以下命令，可复现故障并验证修复。两次运行的测试范围可在[清单](../repro/cases.json)中按 `B16` 核对。

Run from the `doc` checkout to reproduce and verify. Look up `B16` in the [manifest](../repro/cases.json) for the exact tests on each side.

```bash
python docs/bugfixes/repro/with_services.py B16
```

以下为修复分支的 pytest 命令，需先配置上述环境和相应服务。 / The underlying command runs on the fix with the listed environment and services active.

```bash
python -B -m pytest -q -ra --tb=short -p no:cacheprovider test/cpu_only/test_list_input_keys.py test/cpu_only/test_pipeline_compile_lifecycle.py test/cpu_only/test_dedup_single_input_keys.py
```

## 变更文件 / Changed files

- [`dataflow/pipeline/nodes.py`](https://github.com/QIW9/DataFlow/blob/d6707c7dd22e4813aff87c0dcd15cb221cb30295/dataflow/pipeline/nodes.py)
- [`test/cpu_only/test_list_input_keys.py`](https://github.com/QIW9/DataFlow/blob/d6707c7dd22e4813aff87c0dcd15cb221cb30295/test/cpu_only/test_list_input_keys.py)
