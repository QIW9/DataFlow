# B43 · 按 SQLite 字面量语义获取嵌入文本

**Decode escaped SQL literals before embedding**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b43-embedding-literals`](https://github.com/QIW9/DataFlow/tree/fix/b43-embedding-literals) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [76002e3](https://github.com/QIW9/DataFlow/commit/76002e3de3866796e44c62e040a6c183ae4592ad) · `76002e3de3866796e44c62e040a6c183ae4592ad` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...76002e3de3866796e44c62e040a6c183ae4592ad) |

## 修复说明

正则捕获了原始 SQL 片段。通过 sqlglot 的 SQLite 分词器识别支持的 `lembed` 字面量调用，用解码后的文本获取向量并按原始位置替换调用。

### 验证与兼容性

真实 MiniLM 生成 384 维向量，sqlite-vec 对四条原生文本参考向量的 L2 距离均为 0，同时检查缓存与注释。未据此推断检索排名的变化。

## What changed and why

The regular expression captured raw SQL spelling. Use sqlglot's SQLite tokenizer to identify supported literal `lembed` calls, embed the decoded text and replace each call using its source offsets.

### Verification and compatibility

Real MiniLM produced 384-dimensional embeddings. In sqlite-vec, L2 distance to all four native-text references was zero. Checked cache keys and comments as well. Retrieval ranking was outside this measurement.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · SQLite 3.42.0 · sqlite-vec 0.1.9 · all-MiniLM-L6-v2 · sqlglot 30.41.0

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `1 failed in 14.90s` |
| 修复及相关测试 / Fix and related checks | `2 passed in 14.86s` |

从 `doc` 根目录运行以下命令，可复现故障并验证修复。两次运行的测试范围可在[清单](../repro/cases.json)中按 `B43` 核对。

Run from the `doc` checkout to reproduce and verify. Look up `B43` in the [manifest](../repro/cases.json) for the exact tests on each side.

```bash
python docs/bugfixes/repro/with_services.py B43
```

以下为修复分支的 pytest 命令，需先配置上述环境和相应服务。 / The underlying command runs on the fix with the listed environment and services active.

```bash
python -B -m pytest -q -ra --tb=short -p no:cacheprovider test/cpu_only/test_embedding_literals.py test/cpu_only/test_text2sql_compare_missing_db.py
```

## 变更文件 / Changed files

- [`dataflow/utils/text2sql/database_manager.py`](https://github.com/QIW9/DataFlow/blob/76002e3de3866796e44c62e040a6c183ae4592ad/dataflow/utils/text2sql/database_manager.py)
- [`test/cpu_only/test_embedding_literals.py`](https://github.com/QIW9/DataFlow/blob/76002e3de3866796e44c62e040a6c183ae4592ad/test/cpu_only/test_embedding_literals.py)
