# B10 · 写 JSON 和 JSONL 将非零小数写成零

**JSON writers round nonzero weights to zero**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [PR 文稿 / PR draft](PR.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 优先级 / Priority | P1 |
| 复现基线 / Reproduced on | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 环境 / Environment | DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · pandas 2.3.3 · NumPy 1.26.4 · local filesystem |
| 回归用例 / Regression | [`test/cpu_only/test_json_precision.py`](https://github.com/QIW9/DataFlow/blob/ef3f0f30ff96bf97d636fd82eab2e0c23bbc6c8b/test/cpu_only/test_json_precision.py) |

## 复现步骤与实际结果

只对文本做小写变换，再读回 JSON 和 JSONL。`1.23e-11` 变成 `0.0`，`0.1234567890123` 被截为 `0.123456789`。另写入包含 `pd.NA` 和 `pd.NaT` 的对象列与嵌套权重，重新读到字符串 `"<NA>"`、`"NaT"`。

### 预期结果

未修改的有限浮点数应能按 Python 浮点精度往返，非有限值和缺失标记应写为 JSON `null`，同名的真实文本必须保留。

## Steps and observed behavior

Lowercase a text column and reopen the JSON and JSONL files. `1.23e-11` becomes `0.0` and `0.1234567890123` becomes `0.123456789`. Writing object columns and nested weights containing `pd.NA` or `pd.NaT` also yields the strings `"<NA>"` and `"NaT"`.

### Expected behavior

Unmodified finite values must round-trip at Python float precision. Encode non-finite and missing values as JSON `null` and preserve literal text with the same spelling.

## 基线复现 / Baseline replay

仅将该分支的新增回归测试复制到临时基线目录，业务代码保持基线版本。请先按[环境说明](../VERIFICATION.md)准备，再从 `doc` 根目录运行。

Copy only the new regression test to a temporary export of the base. The application code stays at the base revision. Prepare the [environment](../VERIFICATION.md) and run from the `doc` checkout.

```bash
python docs/bugfixes/repro/with_services.py B10 --stage base
```

实际失败用例及 pytest 摘要如下。复现脚本核对这些失败项，符合预期时自身返回成功。

The following test IDs failed on the base. The wrapper succeeds when pytest reproduces this failure set.

```text
test/cpu_only/test_json_precision.py::test_float_round_trip_after_lowercasing[FileStorage-json]
test/cpu_only/test_json_precision.py::test_float_round_trip_after_lowercasing[FileStorage-jsonl]
test/cpu_only/test_json_precision.py::test_float_round_trip_after_lowercasing[LazyFileStorage-jsonl]
test/cpu_only/test_json_precision.py::test_float_round_trip_after_lowercasing[BatchedFileStorage-jsonl]
test/cpu_only/test_json_precision.py::test_float_round_trip_after_lowercasing[StreamBatchedFileStorage-jsonl]
test/cpu_only/test_json_precision.py::test_nested_weights_and_missing_values[jsonl]
test/cpu_only/test_json_precision.py::test_nested_weights_and_missing_values[json]
test/cpu_only/test_json_precision.py::test_pandas_missing_weights_are_null_without_coercing_text[False-FileStorage-json]
test/cpu_only/test_json_precision.py::test_pandas_missing_weights_are_null_without_coercing_text[False-FileStorage-jsonl]
test/cpu_only/test_json_precision.py::test_pandas_missing_weights_are_null_without_coercing_text[False-LazyFileStorage-jsonl]
test/cpu_only/test_json_precision.py::test_pandas_missing_weights_are_null_without_coercing_text[False-BatchedFileStorage-jsonl]
test/cpu_only/test_json_precision.py::test_pandas_missing_weights_are_null_without_coercing_text[False-StreamBatchedFileStorage-jsonl]
test/cpu_only/test_json_precision.py::test_pandas_missing_weights_are_null_without_coercing_text[True-FileStorage-json]
test/cpu_only/test_json_precision.py::test_pandas_missing_weights_are_null_without_coercing_text[True-FileStorage-jsonl]
test/cpu_only/test_json_precision.py::test_pandas_missing_weights_are_null_without_coercing_text[True-LazyFileStorage-jsonl]
test/cpu_only/test_json_precision.py::test_pandas_missing_weights_are_null_without_coercing_text[True-BatchedFileStorage-jsonl]
test/cpu_only/test_json_precision.py::test_pandas_missing_weights_are_null_without_coercing_text[True-StreamBatchedFileStorage-jsonl]
17 failed in 1.07s
```
