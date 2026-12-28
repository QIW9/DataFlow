# B55 · 统一会话示例与客户端的环境变量

**Match the conversation example to the client environment**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b55-conversation-env`](https://github.com/QIW9/DataFlow/tree/fix/b55-conversation-env) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [aba1c53](https://github.com/QIW9/DataFlow/commit/aba1c538079d60c02baecdf1946bcff2aa16172e) · `aba1c538079d60c02baecdf1946bcff2aa16172e` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...aba1c538079d60c02baecdf1946bcff2aa16172e) |

## 修复说明

统一检查与错误提示，支持 `DF_API_URL` 和 `DF_MODEL_NAME`，并在 finally 中清理客户端。未指定地址时沿用 OpenAI 兼容的默认服务地址。

### 验证与兼容性

显式指定本机 URL，只提供 `DF_API_KEY` 这一项密钥变量即完成一次 Qwen 请求，核对四条消息的角色顺序和实际响应。只设旧变量时提前失败。全程未访问原外部地址。

## What changed and why

Align the check and diagnostic, accept `DF_API_URL` and `DF_MODEL_NAME`, and clean up the client in a finally block. Without an override the example defaults to the OpenAI endpoint.

### Verification and compatibility

With an explicit loopback URL and only `DF_API_KEY` as the key variable, Qwen received one request. Verified all four message roles in order and the actual reply. The legacy key alone failed early. The original external endpoint was never contacted.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · Qwen2.5-0.5B-Instruct · Transformers 4.57.6 · loopback HTTP

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `1 failed in 14.28s` |
| 修复及相关测试 / Fix and related checks | `1 passed in 17.55s` |

从 `doc` 根目录运行以下命令，可复现故障并验证修复。两次运行的测试范围可在[清单](../repro/cases.json)中按 `B55` 核对。

Run from the `doc` checkout to reproduce and verify. Look up `B55` in the [manifest](../repro/cases.json) for the exact tests on each side.

```bash
python docs/bugfixes/repro/with_services.py B55
```

从 `doc` 运行，脚本会强制使用本机地址。 / Run from `doc`. The launcher enforces loopback.

```bash
python docs/bugfixes/repro/with_services.py B55 --stage fixed
```

## 变更文件 / Changed files

- [`test/test_API_conversations.py`](https://github.com/QIW9/DataFlow/blob/aba1c538079d60c02baecdf1946bcff2aa16172e/test/test_API_conversations.py)
