# B09 · 含空值的长整数列合并两个不同 ID

**Nullable integer columns collapse distinct large IDs**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [PR 文稿 / PR draft](PR.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 优先级 / Priority | P1 |
| 复现基线 / Reproduced on | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 环境 / Environment | DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · pandas 2.3.3 · NumPy 1.26.4 · local filesystem |
| 回归用例 / Regression | [`test/cpu_only/test_nullable_integers.py`](https://github.com/QIW9/DataFlow/blob/ec2be5971f180321a948b609e29af28c527f5e78/test/cpu_only/test_nullable_integers.py) |

## 复现步骤与实际结果

将 `9007199254740993`、`9007199254740992`、`null` 与负长整数写入 JSONL，只把文本改为小写。读入时前两个 ID 已相等，写回无法区分。

### 预期结果

保留输入 ID 的数值与整数类型，空值仍序列化为 `null`。

## Steps and observed behavior

Put `9007199254740993`, `9007199254740992`, `null` and a large negative ID in JSONL. Lowercase only the text. The first two IDs become equal on read and remain indistinguishable in the output.

### Expected behavior

Keep the exact integer values and types and serialize missing IDs as `null`.

## 基线复现 / Baseline replay

仅将该分支的新增回归测试复制到临时基线目录，业务代码保持基线版本。请先按[环境说明](../VERIFICATION.md)准备，再从 `doc` 根目录运行。

Copy only the new regression test to a temporary export of the base. The application code stays at the base revision. Prepare the [environment](../VERIFICATION.md) and run from the `doc` checkout.

```bash
python docs/bugfixes/repro/with_services.py B09 --stage base
```

实际失败用例及 pytest 摘要如下。复现脚本核对这些失败项，符合预期时自身返回成功。

The following test IDs failed on the base. The wrapper succeeds when pytest reproduces this failure set.

```text
test/cpu_only/test_nullable_integers.py::test_numeric_ids_survive_a_text_only_pipeline[False-FileStorage]
test/cpu_only/test_nullable_integers.py::test_numeric_ids_survive_a_text_only_pipeline[False-LazyFileStorage]
test/cpu_only/test_nullable_integers.py::test_numeric_ids_survive_a_text_only_pipeline[False-BatchedFileStorage]
test/cpu_only/test_nullable_integers.py::test_numeric_ids_survive_a_text_only_pipeline[False-StreamBatchedFileStorage]
test/cpu_only/test_nullable_integers.py::test_numeric_ids_survive_a_text_only_pipeline[True-FileStorage]
test/cpu_only/test_nullable_integers.py::test_numeric_ids_survive_a_text_only_pipeline[True-LazyFileStorage]
test/cpu_only/test_nullable_integers.py::test_numeric_ids_survive_a_text_only_pipeline[True-BatchedFileStorage]
test/cpu_only/test_nullable_integers.py::test_numeric_ids_survive_a_text_only_pipeline[True-StreamBatchedFileStorage]
test/cpu_only/test_nullable_integers.py::test_json_array_with_sparse_integer_ids[FileStorage]
test/cpu_only/test_nullable_integers.py::test_json_array_with_sparse_integer_ids[LazyFileStorage]
10 failed in 1.05s
```
