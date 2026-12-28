# B29 · 阻止抓取错误进入知识文本

**Stop failed fetches from becoming training text**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b29-fetch-failure`](https://github.com/QIW9/DataFlow/tree/fix/b29-fetch-failure) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [1d359d5](https://github.com/QIW9/DataFlow/commit/1d359d5f5b439eed033c3c29234ea63066459f65) · `1d359d5f5b439eed033c3c29234ea63066459f65` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...1d359d5f5b439eed033c3c29234ea63066459f65) |

## 修复说明

失败分支原来把诊断字符串写进成功文件。改为记录错误并立即返回空路径，提取结果为空时也停止写入，并保留原有错误日志格式。

### 验证与兼容性

真实本机 HTTP 404 对应的 `text_path` 和 `chunk_path` 均为空，未生成 `url_0.md`。同批有效 HTML 的分块保留 green。另用空 HTML 校验无 Markdown 产物。该变更处理失败传播，未改变网络抓取策略。

## What changed and why

The failure path wrote diagnostic prose into a successful artifact. Log the error, return an empty path and suppress writes for empty extraction results while preserving the extraction diagnostic.

### Verification and compatibility

For a real loopback HTTP 404, both `text_path` and `chunk_path` were empty and `url_0.md` was absent. The valid HTML yielded green in the same batch. A separate empty HTML document produced no Markdown. Network retrieval policy is unchanged.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · loopback HTTP · trafilatura 2.4.0 · MiniLM tokenizer

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `2 failed, 1 warning in 9.46s` |
| 修复及相关测试 / Fix and related checks | `12 passed, 1 warning in 9.42s` |

从 `doc` 根目录运行以下命令，可复现故障并验证修复。两次运行的测试范围可在[清单](../repro/cases.json)中按 `B29` 核对。

Run from the `doc` checkout to reproduce and verify. Look up `B29` in the [manifest](../repro/cases.json) for the exact tests on each side.

```bash
python docs/bugfixes/repro/with_services.py B29
```

以下为修复分支的 pytest 命令，需先配置上述环境和相应服务。 / The underlying command runs on the fix with the listed environment and services active.

```bash
python -B -m pytest -q -ra --tb=short -p no:cacheprovider test/cpu_only/test_fetch_failure.py test/cpu_only/test_kbc_chunk_long_document.py test/cpu_only/test_log_message_arguments.py
```

## 变更文件 / Changed files

- [`dataflow/operators/knowledge_cleaning/generate/mineru_operators.py`](https://github.com/QIW9/DataFlow/blob/1d359d5f5b439eed033c3c29234ea63066459f65/dataflow/operators/knowledge_cleaning/generate/mineru_operators.py)
- [`test/cpu_only/test_fetch_failure.py`](https://github.com/QIW9/DataFlow/blob/1d359d5f5b439eed033c3c29234ea63066459f65/test/cpu_only/test_fetch_failure.py)
