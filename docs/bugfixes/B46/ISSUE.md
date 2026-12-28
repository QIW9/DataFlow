# B46 · 可选 evidence 字段在编译时被当作必需列

**Compilation treats optional Text2SQL evidence as required**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [PR 文稿 / PR draft](PR.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 优先级 / Priority | P2 |
| 复现基线 / Reproduced on | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 环境 / Environment | DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · SQLite 3.42.0 · local files |
| 回归用例 / Regression | [`test/cpu_only/test_optional_evidence.py`](https://github.com/QIW9/DataFlow/blob/4536417ba976e4f166ad637da32bc42e3ac0ebb6/test/cpu_only/test_optional_evidence.py) |

## 复现步骤与实际结果

只提供问题和库 ID，直接调用 `Text2SQLPromptGenerator` 可以生成提示，放进流水线按默认参数 `compile()` 却提示缺少 `evidence`。

### 预期结果

直接和编译执行应一致。有证据时应使用该字段，缺少真正必需的问题字段仍应提前失败。

## Steps and observed behavior

Supply a question and database ID. Direct `Text2SQLPromptGenerator` execution builds a prompt, but `compile()` with default options reports a missing `evidence` column.

### Expected behavior

Compiled and direct execution must agree. Use evidence when present and continue to reject a missing required question.

## 基线复现 / Baseline replay

仅将该分支的新增回归测试复制到临时基线目录，业务代码保持基线版本。请先按[环境说明](../VERIFICATION.md)准备，再从 `doc` 根目录运行。

Copy only the new regression test to a temporary export of the base. The application code stays at the base revision. Prepare the [environment](../VERIFICATION.md) and run from the `doc` checkout.

```bash
python docs/bugfixes/repro/with_services.py B46 --stage base
```

实际失败用例及 pytest 摘要如下。复现脚本核对这些失败项，符合预期时自身返回成功。

The following test IDs failed on the base. The wrapper succeeds when pytest reproduces this failure set.

```text
test/cpu_only/test_optional_evidence.py::test_compilation_and_direct_execution_match[False]
1 failed, 1 passed in 1.49s
```
