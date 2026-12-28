# B37 · VQA 跳过空路径后无法对齐原始表

**A blank image path breaks VQA row alignment**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [PR 文稿 / PR draft](PR.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 优先级 / Priority | P2 |
| 复现基线 / Reproduced on | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 环境 / Environment | DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · SmolVLM-256M-Instruct · Transformers 4.57.6 · loopback HTTP |
| 回归用例 / Regression | [`test/cpu_only/test_vqa_alignment.py`](https://github.com/QIW9/DataFlow/blob/a7e0eba1cb49c67b3d77058f55d9b603fac0c159/test/cpu_only/test_vqa_alignment.py) |

## 复现步骤与实际结果

在三张图片中将中间路径留空。`PromptedVQAGenerator` 只请求两张图，却把两条回复直接赋给三行表，触发长度不匹配。全部路径为空时也无法正确输出。

### 预期结果

仅请求有效图片，按原位置写回回复，空路径行保留空字符串。所有路径为空时无需请求。

## Steps and observed behavior

Leave the middle path blank among three images. `PromptedVQAGenerator` requests two images but assigns the two replies to a three-row frame, causing a length mismatch. All-empty inputs also fail.

### Expected behavior

Request only populated image paths, restore replies to their original rows and use empty strings for blank paths. An all-empty batch requires no request.

## 基线复现 / Baseline replay

仅将该分支的新增回归测试复制到临时基线目录，业务代码保持基线版本。请先按[环境说明](../VERIFICATION.md)准备，再从 `doc` 根目录运行。

Copy only the new regression test to a temporary export of the base. The application code stays at the base revision. Prepare the [environment](../VERIFICATION.md) and run from the `doc` checkout.

```bash
python docs/bugfixes/repro/with_services.py B37 --stage base
```

实际失败用例及 pytest 摘要如下。复现脚本核对这些失败项，符合预期时自身返回成功。

The following test IDs failed on the base. The wrapper succeeds when pytest reproduces this failure set.

```text
test/cpu_only/test_vqa_alignment.py::test_blank_image_path_preserves_positions
test/cpu_only/test_vqa_alignment.py::test_all_empty_images_do_not_request_generation
2 failed in 21.07s
```
