# B43 · 向量 SQL 中的转义撇号被直接送入嵌入模型

**Escaped apostrophes change the text embedded by vector SQL**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [PR 文稿 / PR draft](PR.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 优先级 / Priority | P1 |
| 复现基线 / Reproduced on | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 环境 / Environment | DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · SQLite 3.42.0 · sqlite-vec 0.1.9 · all-MiniLM-L6-v2 · sqlglot 30.41.0 |
| 回归用例 / Regression | [`test/cpu_only/test_embedding_literals.py`](https://github.com/QIW9/DataFlow/blob/76002e3de3866796e44c62e040a6c183ae4592ad/test/cpu_only/test_embedding_literals.py) |

## 复现步骤与实际结果

将 `lembed('mini', 'children''s car')` 交给向量查询。SQLite 原生值是 `children's car`，模型却收到包含两个撇号的转义写法，导致向量偏移。

### 预期结果

模型及缓存应使用与 SQLite 一致的解码文本，注释或普通字符串中的类调用文本不应改写。

## Steps and observed behavior

Run a vector query with `lembed('mini', 'children''s car')`. SQLite decodes the value as `children's car`, but the model receives the doubled apostrophe and returns a different vector.

### Expected behavior

Use SQLite's decoded text for both the embedding and its cache key. Leave call-like text in comments and ordinary strings untouched.

## 基线复现 / Baseline replay

仅将该分支的新增回归测试复制到临时基线目录，业务代码保持基线版本。请先按[环境说明](../VERIFICATION.md)准备，再从 `doc` 根目录运行。

Copy only the new regression test to a temporary export of the base. The application code stays at the base revision. Prepare the [environment](../VERIFICATION.md) and run from the `doc` checkout.

```bash
python docs/bugfixes/repro/with_services.py B43 --stage base
```

实际失败用例及 pytest 摘要如下。复现脚本核对这些失败项，符合预期时自身返回成功。

The following test IDs failed on the base. The wrapper succeeds when pytest reproduces this failure set.

```text
test/cpu_only/test_embedding_literals.py::test_lembed_matches_native_sqlite_text
1 failed in 14.90s
```
