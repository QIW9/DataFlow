# B50 · 中英文 README 的首个算子示例使用未定义的 self

**Both README quick starts reference an undefined self**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [PR 文稿 / PR draft](PR.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 优先级 / Priority | P2 |
| 复现基线 / Reproduced on | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 环境 / Environment | DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · Qwen2.5-0.5B-Instruct · Transformers 4.57.6 · loopback HTTP |
| 回归用例 / Regression | [`test/cpu_only/test_readme_storage.py`](https://github.com/QIW9/DataFlow/blob/81425c5be2b940aeb6567943664dd95169c8e5df/test/cpu_only/test_readme_storage.py) |

## 复现步骤与实际结果

从中英文 README 直接提取首个 `PromptedGenerator` 示例，准备两条数学题并将地址改为本机模型。脚本在 `self.storage.step()` 处报 `NameError`，请求数为零。

### 预期结果

两种语言的独立代码块都应使用刚创建的存储对象并写出两条结果。

## Steps and observed behavior

Extract the first `PromptedGenerator` example from each README, supply two math questions and point the endpoint at a local model. Both scripts fail at `self.storage.step()` with `NameError` before any request.

### Expected behavior

Each standalone snippet should use the storage object it just created and write both outputs.

## 基线复现 / Baseline replay

仅将该分支的新增回归测试复制到临时基线目录，业务代码保持基线版本。请先按[环境说明](../VERIFICATION.md)准备，再从 `doc` 根目录运行。

Copy only the new regression test to a temporary export of the base. The application code stays at the base revision. Prepare the [environment](../VERIFICATION.md) and run from the `doc` checkout.

```bash
python docs/bugfixes/repro/with_services.py B50 --stage base
```

实际失败用例及 pytest 摘要如下。复现脚本核对这些失败项，符合预期时自身返回成功。

The following test IDs failed on the base. The wrapper succeeds when pytest reproduces this failure set.

```text
test/cpu_only/test_readme_storage.py::test_quick_start_calls_the_operator[README.md]
test/cpu_only/test_readme_storage.py::test_quick_start_calls_the_operator[README-zh.md]
2 failed in 37.29s
```
