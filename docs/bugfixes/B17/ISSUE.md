# B17 · FileStorage.write([]) 访问空列表首项

**Writing an empty list raises IndexError**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [PR 文稿 / PR draft](PR.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 优先级 / Priority | P2 |
| 复现基线 / Reproduced on | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 环境 / Environment | DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · pandas 2.3.3 · NumPy 1.26.4 · local filesystem |
| 回归用例 / Regression | [`test/cpu_only/test_empty_list.py`](https://github.com/QIW9/DataFlow/blob/66853dab4a0994d4bfdcf8f6afc458e9259190f9/test/cpu_only/test_empty_list.py) |

## 复现步骤与实际结果

正确调用 `step()` 后写入 `[]`，普通和延迟存储都会尝试访问首项，出现 `IndexError`，无法发布可回读的零行结果。

### 预期结果

新建存储实例回读应得到空列表，原始输入字节保持不变。

## Steps and observed behavior

Call `step()` and then `write([])`. Regular and lazy file storage try to inspect the first element, raising `IndexError` before publishing an empty result.

### Expected behavior

A fresh reader should return an empty list and the source bytes should remain unchanged.

## 基线复现 / Baseline replay

仅将该分支的新增回归测试复制到临时基线目录，业务代码保持基线版本。请先按[环境说明](../VERIFICATION.md)准备，再从 `doc` 根目录运行。

Copy only the new regression test to a temporary export of the base. The application code stays at the base revision. Prepare the [environment](../VERIFICATION.md) and run from the `doc` checkout.

```bash
python docs/bugfixes/repro/with_services.py B17 --stage base
```

实际失败用例及 pytest 摘要如下。复现脚本核对这些失败项，符合预期时自身返回成功。

The following test IDs failed on the base. The wrapper succeeds when pytest reproduces this failure set.

```text
test/cpu_only/test_empty_list.py::test_empty_list_publishes_readable_zero_rows[json-FileStorage]
test/cpu_only/test_empty_list.py::test_empty_list_publishes_readable_zero_rows[json-LazyFileStorage]
test/cpu_only/test_empty_list.py::test_empty_list_publishes_readable_zero_rows[jsonl-FileStorage]
test/cpu_only/test_empty_list.py::test_empty_list_publishes_readable_zero_rows[jsonl-LazyFileStorage]
test/cpu_only/test_empty_list.py::test_empty_list_publishes_readable_zero_rows[csv-FileStorage]
test/cpu_only/test_empty_list.py::test_empty_list_publishes_readable_zero_rows[csv-LazyFileStorage]
test/cpu_only/test_empty_list.py::test_empty_list_publishes_readable_zero_rows[parquet-FileStorage]
test/cpu_only/test_empty_list.py::test_empty_list_publishes_readable_zero_rows[parquet-LazyFileStorage]
8 failed in 1.07s
```
