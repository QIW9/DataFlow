# B55 · 多轮对话示例要求的环境变量与客户端默认值不同

**The conversation example checks a different environment variable from the client**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [PR 文稿 / PR draft](PR.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 优先级 / Priority | P3 |
| 复现基线 / Reproduced on | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 环境 / Environment | DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · Qwen2.5-0.5B-Instruct · Transformers 4.57.6 · loopback HTTP |
| 回归用例 / Regression | [`test/test_API_conversations.py`](https://github.com/QIW9/DataFlow/blob/aba1c538079d60c02baecdf1946bcff2aa16172e/test/test_API_conversations.py) |

## 复现步骤与实际结果

原示例先检查 `API_KEY`，客户端默认读取 `DF_API_KEY`。在只替换服务地址的本机副本中，单独设置任意一个变量都在发送前失败，同时设置才成功。

### 预期结果

示例应与客户端统一使用 `DF_API_KEY`，并允许明确配置兼容服务地址和模型。

## Steps and observed behavior

The example checks `API_KEY` while the client reads `DF_API_KEY`. In a local copy with only the endpoint changed, either variable alone fails before sending. Setting both works.

### Expected behavior

Use `DF_API_KEY` consistently with the client and allow an explicit compatible endpoint and model.

## 基线复现 / Baseline replay

基线临时副本仅将地址替换为本机服务，两边都只设置 `DF_API_KEY` 这一项密钥变量。请用下方脚本复现。请先按[环境说明](../VERIFICATION.md)准备，再从 `doc` 根目录运行。

The temporary baseline copy redirects the endpoint to loopback. Both runs supply only `DF_API_KEY` as the key variable. Use the replay command below. Prepare the [environment](../VERIFICATION.md) and run from the `doc` checkout.

```bash
python docs/bugfixes/repro/with_services.py B55 --stage base
```

实际失败用例及 pytest 摘要如下。复现脚本核对这些失败项，符合预期时自身返回成功。

The following test IDs failed on the base. The wrapper succeeds when pytest reproduces this failure set.

```text
test/test_API_conversations.py::test_openai_serving
1 failed in 14.28s
```
