# B35 · FormatStrPromptedGenerator 默认构造方式不可用

**The default format prompt cannot be constructed**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [PR 文稿 / PR draft](PR.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 优先级 / Priority | P2 |
| 复现基线 / Reproduced on | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 环境 / Environment | DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · Qwen2.5-0.5B-Instruct · Transformers 4.57.6 · loopback HTTP |
| 回归用例 / Regression | [`test/cpu_only/test_template_default.py`](https://github.com/QIW9/DataFlow/blob/dc1a504fb01863c88eb49967028b2e8c949114aa/test/cpu_only/test_template_default.py) |

## 复现步骤与实际结果

仅向 `FormatStrPromptedGenerator` 传入模型服务，计划将 `input_text` 绑定到 `text`。构造时就报 `Invalid prompt_template type: builtins.type`。显式传 `FormatStrPrompt()` 可以运行。

### 预期结果

省略模板应与显式创建默认模板产生相同请求，不同生成器应各自拥有模板实例。

## Steps and observed behavior

Construct `FormatStrPromptedGenerator` with just a serving client and bind `input_text` to `text`. Construction raises `Invalid prompt_template type: builtins.type`. Passing `FormatStrPrompt()` works.

### Expected behavior

Omitting the template should yield the same request as an explicit default instance. Separate generators should own distinct templates.

## 基线复现 / Baseline replay

仅将该分支的新增回归测试复制到临时基线目录，业务代码保持基线版本。请先按[环境说明](../VERIFICATION.md)准备，再从 `doc` 根目录运行。

Copy only the new regression test to a temporary export of the base. The application code stays at the base revision. Prepare the [environment](../VERIFICATION.md) and run from the `doc` checkout.

```bash
python docs/bugfixes/repro/with_services.py B35 --stage base
```

实际失败用例及 pytest 摘要如下。复现脚本核对这些失败项，符合预期时自身返回成功。

The following test IDs failed on the base. The wrapper succeeds when pytest reproduces this failure set.

```text
test/cpu_only/test_template_default.py::test_default_matches_explicit_instance
test/cpu_only/test_template_default.py::test_default_prompt_isolated_without_a_server
2 failed in 14.69s
```
