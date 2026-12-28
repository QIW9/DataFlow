# B53 · 安装检查通过，两个数据集加载入口仍会失败

**Dependency checks pass while both dataset loaders fail**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [PR 文稿 / PR draft](PR.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 优先级 / Priority | P2 |
| 复现基线 / Reproduced on | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 环境 / Environment | DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · ModelScope 1.40.3 · datasets 2.14.4 → 4.0.0 · local corpus |
| 回归用例 / Regression | [`test/cpu_only/test_dataset_versions.py`](https://github.com/QIW9/DataFlow/blob/5a84459277ade7706e6d9c5cd85cac790115d9a3/test/cpu_only/test_dataset_versions.py) |

## 复现步骤与实际结果

用同一份三行 JSONL 分别通过本地路径、`hf:` 和 `ms:` 运行问答去重，在普通与延迟存储各测一次。`datasets 2.14.4` 组合能通过包依赖检查，但 Hugging Face 报路径通配错误，ModelScope 缺 `LargeList`。

### 预期结果

六条真实加载路径都应读入相同语料，并在过滤后保留 ID 1、2。

## Steps and observed behavior

Use the same three-record local corpus via file, `hf:` and `ms:` routes in regular and lazy storage. A dependency check passes with `datasets 2.14.4`, but Hugging Face raises an invalid glob error and ModelScope cannot import `LargeList`.

### Expected behavior

All six loader paths should read the same corpus and keep IDs 1 and 2 after filtering.

## 基线复现 / Baseline replay

同一测试和本地数据分别使用两组依赖。基线为 `datasets 2.14.4`，修复环境为 `4.0.0`。请先按[环境说明](../VERIFICATION.md)准备，再从 `doc` 根目录运行。

The same tests and local corpus use separate dependency sets with `datasets 2.14.4` on the base and `4.0.0` on the fix. Prepare the [environment](../VERIFICATION.md) and run from the `doc` checkout.

```bash
python docs/bugfixes/repro/with_services.py B53 --stage base
```

实际失败用例及 pytest 摘要如下。复现脚本核对这些失败项，符合预期时自身返回成功。

The following test IDs failed on the base. The wrapper succeeds when pytest reproduces this failure set.

```text
test/cpu_only/test_dataset_versions.py::test_local_corpus_through_dataset_loaders[hf-FileStorage]
test/cpu_only/test_dataset_versions.py::test_local_corpus_through_dataset_loaders[hf-LazyFileStorage]
test/cpu_only/test_dataset_versions.py::test_local_corpus_through_dataset_loaders[ms-FileStorage]
test/cpu_only/test_dataset_versions.py::test_local_corpus_through_dataset_loaders[ms-LazyFileStorage]
4 failed, 2 passed in 4.08s
```
