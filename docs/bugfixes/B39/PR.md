# B39 · 为 ClickHouse 写入合法 JSON

**Encode sparse ClickHouse rows as valid JSON**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b39-myscale-json`](https://github.com/QIW9/DataFlow/tree/fix/b39-myscale-json) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [a86c263](https://github.com/QIW9/DataFlow/commit/a86c26383e38248892dd46f3c37b741cf62f82c0) · `a86c26383e38248892dd46f3c37b741cf62f82c0` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...a86c26383e38248892dd46f3c37b741cf62f82c0) |

## 修复说明

稀疏字典转表后产生缺值，默认编码器允许非有限值。保留原始对象并复制调用方的表，递归规范数组、标量和缺失值，再以 `allow_nan=False` 编码。

### 验证与兼容性

验证稀疏字典、嵌套非有限值和 DataFrame 输入。独立查询显示每行 `isValidJSON=1`，原表列未被增改。非有限值写为 JSON 空值。

## What changed and why

Sparse frames introduced missing values and the encoder permitted non-finite numbers. Preserve original objects, copy caller frames, normalize nested arrays, scalars and missing values, and encode with `allow_nan=False`.

### Verification and compatibility

Checked sparse dictionaries, nested non-finite values and DataFrame input. Independent queries returned `isValidJSON=1` for every row and caller columns stayed unchanged. Non-finite values become JSON null.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · ClickHouse 25.8.12.129 · clickhouse-driver 0.2.11 · Memory tables

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `3 failed in 1.16s` |
| 修复及相关测试 / Fix and related checks | `3 passed in 1.18s` |

从 `doc` 根目录运行以下命令，可复现故障并验证修复。两次运行的测试范围可在[清单](../repro/cases.json)中按 `B39` 核对。

Run from the `doc` checkout to reproduce and verify. Look up `B39` in the [manifest](../repro/cases.json) for the exact tests on each side.

```bash
python docs/bugfixes/repro/with_services.py B39
```

以下为修复分支的 pytest 命令，需先配置上述环境和相应服务。 / The underlying command runs on the fix with the listed environment and services active.

```bash
python -B -m pytest -q -ra --tb=short -p no:cacheprovider test/cpu_only/test_myscale_json.py
```

## 变更文件 / Changed files

- [`dataflow/utils/storage.py`](https://github.com/QIW9/DataFlow/blob/a86c26383e38248892dd46f3c37b741cf62f82c0/dataflow/utils/storage.py)
- [`test/cpu_only/test_myscale_json.py`](https://github.com/QIW9/DataFlow/blob/a86c26383e38248892dd46f3c37b741cf62f82c0/test/cpu_only/test_myscale_json.py)
