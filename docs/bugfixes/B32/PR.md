# B32 · 在写入前核对读取错误文件路径

**Reject colliding JSONL error paths before writing**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b32-error-ledger`](https://github.com/QIW9/DataFlow/tree/fix/b32-error-ledger) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [a2e64cb](https://github.com/QIW9/DataFlow/commit/a2e64cbeafd3daccdc74fb82d5c0c1e7b73ccde3) · `a2e64cbeafd3daccdc74fb82d5c0c1e7b73ccde3` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...a2e64cbeafd3daccdc74fb82d5c0c1e7b73ccde3) |

## 修复说明

原路径校验遗漏读取错误文件。解析实际路径并核对输入、成功输出、状态导出、状态目录以及已有文件的身份，阻止同名和链接别名。

### 验证与兼容性

成功文件、状态导出、状态目录、软链接、硬链接五种冲突均为零请求，旧文件不变。路径分开时本机 Qwen 回复两条，错误文件保留第 2 行。

## What changed and why

The original path checks omitted the read ledger. Resolve it against the input, success file, outcomes export and state directory. Check existing file identity as well to catch aliases.

### Verification and compatibility

Five conflict cases covering the success file, outcomes, state directory, symlink and hard link produced zero requests and preserved existing output. Separate paths retained line 2 and two local Qwen replies.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · Qwen2.5-0.5B-Instruct · Transformers 4.57.6 · loopback HTTP

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `5 failed, 1 passed in 26.79s` |
| 修复及相关测试 / Fix and related checks | `38 passed in 25.27s` |

从 `doc` 根目录运行以下命令，可复现故障并验证修复。两次运行的测试范围可在[清单](../repro/cases.json)中按 `B32` 核对。

Run from the `doc` checkout to reproduce and verify. Look up `B32` in the [manifest](../repro/cases.json) for the exact tests on each side.

```bash
python docs/bugfixes/repro/with_services.py B32
```

以下为修复分支的 pytest 命令，需先配置上述环境和相应服务。 / The underlying command runs on the fix with the listed environment and services active.

```bash
python -B -m pytest -q -ra --tb=short -p no:cacheprovider test/cpu_only/test_error_ledger.py test/cpu_only/test_record_ledger.py test/cpu_only/test_jsonl_read_policy.py
```

## 变更文件 / Changed files

- [`dataflow/utils/record_execution.py`](https://github.com/QIW9/DataFlow/blob/a2e64cbeafd3daccdc74fb82d5c0c1e7b73ccde3/dataflow/utils/record_execution.py)
- [`test/cpu_only/test_error_ledger.py`](https://github.com/QIW9/DataFlow/blob/a2e64cbeafd3daccdc74fb82d5c0c1e7b73ccde3/test/cpu_only/test_error_ledger.py)
