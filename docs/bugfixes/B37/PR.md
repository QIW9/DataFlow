# B37 · 将视觉问答回复写回原始行

**Align image replies with their input rows**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b37-vqa-alignment`](https://github.com/QIW9/DataFlow/tree/fix/b37-vqa-alignment) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [a7e0eba](https://github.com/QIW9/DataFlow/commit/a7e0eba1cb49c67b3d77058f55d9b603fac0c159) · `a7e0eba1cb49c67b3d77058f55d9b603fac0c159` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...a7e0eba1cb49c67b3d77058f55d9b603fac0c159) |

## 修复说明

原逻辑压缩请求后丢失位置。记录非空路径所在行，核对回复数量，再填回与输入等长的输出列。

### 验证与兼容性

安装 wheel 并初始化 `vqa.py`，本机 SmolVLM 实际解码图片。完整组、空路径组、两图对照组分别请求 3、2、2 次，输出 3、3、2 行。逐张核对图片摘要和回复，另测全空输入。

## What changed and why

Compacting requests lost row positions. Track the positions of nonblank paths, verify response cardinality and populate a full-length result column.

### Verification and compatibility

Ran the installed wheel's initialized `vqa.py` with local SmolVLM decoding each image. Full, blank-middle and two-image controls made 3, 2 and 2 calls for 3, 3 and 2 output rows. Checked image digests and replies, plus an all-empty input.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · SmolVLM-256M-Instruct · Transformers 4.57.6 · loopback HTTP

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `2 failed in 21.07s` |
| 修复及相关测试 / Fix and related checks | `2 passed in 19.99s` |

从 `doc` 根目录运行以下命令，可复现故障并验证修复。两次运行的测试范围可在[清单](../repro/cases.json)中按 `B37` 核对。

Run from the `doc` checkout to reproduce and verify. Look up `B37` in the [manifest](../repro/cases.json) for the exact tests on each side.

```bash
python docs/bugfixes/repro/with_services.py B37
```

以下为修复分支的 pytest 命令，需先配置上述环境和相应服务。 / The underlying command runs on the fix with the listed environment and services active.

```bash
python -B -m pytest -q -ra --tb=short -p no:cacheprovider test/cpu_only/test_vqa_alignment.py
```

## 变更文件 / Changed files

- [`dataflow/operators/core_vision/generate/prompted_vqa_generator.py`](https://github.com/QIW9/DataFlow/blob/a7e0eba1cb49c67b3d77058f55d9b603fac0c159/dataflow/operators/core_vision/generate/prompted_vqa_generator.py)
- [`test/cpu_only/test_vqa_alignment.py`](https://github.com/QIW9/DataFlow/blob/a7e0eba1cb49c67b3d77058f55d9b603fac0c159/test/cpu_only/test_vqa_alignment.py)
