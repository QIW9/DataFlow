# B24 · CCNet 多字段去重拼接后丢失字段边界

**CCNet deduplication loses field boundaries**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [PR 文稿 / PR draft](PR.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 优先级 / Priority | P1 |
| 复现基线 / Reproduced on | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 环境 / Environment | DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · pandas 2.3.3 · local JSONL |
| 回归用例 / Regression | [`test/cpu_only/test_ccnet_fields.py`](https://github.com/QIW9/DataFlow/blob/c295b89311285cd71b3c01de82b1ff8f8dc3d2e8/test/cpu_only/test_ccnet_fields.py) |

## 复现步骤与实际结果

对字段 `a,b` 输入 `("alpha","beta\nb:\ngamma")` 和 `("alpha\nb:\nbeta","gamma")`，再各重复一次。两组不同字段拼接成相同文本，最终只保留一行。

### 预期结果

两对字段值必须能区分，各自完全相同的副本应被删除。

## Steps and observed behavior

For keys `a,b` use `("alpha","beta\nb:\ngamma")` and `("alpha\nb:\nbeta","gamma")`, then repeat both. Joining the fields produces identical text and only one row survives.

### Expected behavior

Keep both distinct field pairs and remove each exact duplicate.

## 基线复现 / Baseline replay

仅将该分支的新增回归测试复制到临时基线目录，业务代码保持基线版本。请先按[环境说明](../VERIFICATION.md)准备，再从 `doc` 根目录运行。

Copy only the new regression test to a temporary export of the base. The application code stays at the base revision. Prepare the [environment](../VERIFICATION.md) and run from the `doc` checkout.

```bash
python docs/bugfixes/repro/with_services.py B24 --stage base
```

实际失败用例及 pytest 摘要如下。复现脚本核对这些失败项，符合预期时自身返回成功。

The following test IDs failed on the base. The wrapper succeeds when pytest reproduces this failure set.

```text
test/cpu_only/test_ccnet_fields.py::test_ccnet_preserves_embedded_delimiters
1 failed in 1.04s
```
