# B36 · 单字符超过分块上限时无终止条件

**An indivisible Unicode character causes unbounded recursion**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [PR 文稿 / PR draft](PR.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 优先级 / Priority | P2 |
| 复现基线 / Reproduced on | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 环境 / Environment | DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · tiktoken 0.14.0 · cl100k_base · Qwen2.5-0.5B-Instruct |
| 回归用例 / Regression | [`test/cpu_only/test_token_recursion.py`](https://github.com/QIW9/DataFlow/blob/dc0c7824bc265a6ac22a7f4a7e3103916c5082ab/test/cpu_only/test_token_recursion.py) |

## 复现步骤与实际结果

将只含 😀 的 UTF-8 文件交给 `ChunkedPromptedGenerator(max_chunk_len=1)`。`cl100k_base` 对该字符编码为两个词元，拆分最终报 `RecursionError`。

### 预期结果

无法无损分割的字符超过上限时应立即给出明确错误。预算足够时应完整发送一次。

## Steps and observed behavior

Give `ChunkedPromptedGenerator(max_chunk_len=1)` a UTF-8 file containing only 😀. `cl100k_base` encodes the character as two tokens. Splitting eventually raises `RecursionError`.

### Expected behavior

Fail clearly when an indivisible character exceeds the limit. With sufficient budget send the intact character once.

## 基线复现 / Baseline replay

仅将该分支的新增回归测试复制到临时基线目录，业务代码保持基线版本。请先按[环境说明](../VERIFICATION.md)准备，再从 `doc` 根目录运行。

Copy only the new regression test to a temporary export of the base. The application code stays at the base revision. Prepare the [environment](../VERIFICATION.md) and run from the `doc` checkout.

```bash
python docs/bugfixes/repro/with_services.py B36 --stage base
```

实际失败用例及 pytest 摘要如下。复现脚本核对这些失败项，符合预期时自身返回成功。

The following test IDs failed on the base. The wrapper succeeds when pytest reproduces this failure set.

```text
test/cpu_only/test_token_recursion.py::test_single_character_multi_token_chunk[1]
test/cpu_only/test_token_recursion.py::test_indivisible_character_with_an_injected_encoder
2 failed, 1 passed in 15.75s
```
