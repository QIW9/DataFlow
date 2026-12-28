# B53 · 为数据集加载器声明兼容版本下限

**Constrain compatible dataset loader dependencies**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [关联 Issue 文稿 / Related issue draft](ISSUE.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 分支 / Branch | [`fix/b53-dataset-versions`](https://github.com/QIW9/DataFlow/tree/fix/b53-dataset-versions) |
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 修复 / Head | [5a84459](https://github.com/QIW9/DataFlow/commit/5a84459277ade7706e6d9c5cd85cac790115d9a3) · `5a84459277ade7706e6d9c5cd85cac790115d9a3` |
| 改动 / Changes | [独立差异 / Compare commits](https://github.com/QIW9/DataFlow/compare/3de520793fcf650d92444a3ab61b080a47891042...5a84459277ade7706e6d9c5cd85cac790115d9a3) |

## 修复说明

原依赖没有最低版本约束，允许解析到与 ModelScope 或文件系统库不兼容的版本。将 `datasets` 下限设为 `2.21.0`，让解析器选择其余兼容依赖。

### 验证与兼容性

在 2.21.0、3.0.0、3.2.0、4.0.0 的受测组合上六条本地路径都通过，另在干净环境安装 wheel 回归通过。2.20.0 仍缺 `LargeList`。另跑仓库的公开 GSM8K 测试，Hugging Face 输出 7,473 行，与源数据逐条一致。ModelScope 要求执行第三方脚本，保持默认禁用，整例仍退出 1。未安装完整可选 GPU 组件。

## What changed and why

An unconstrained dependency allowed combinations incompatible with ModelScope or the filesystem library. Set a `datasets` floor of `2.21.0` and let the resolver select compatible related dependencies.

### Verification and compatibility

All six local routes passed with the tested 2.21.0, 3.0.0, 3.2.0 and 4.0.0 combinations and with a fresh wheel install. Version 2.20.0 still lacked `LargeList`. In the separate public GSM8K test, all 7,473 Hugging Face records matched the source in order. The full test still exited with status 1 because ModelScope required third-party script execution, which stayed disabled. The full GPU extras were not installed.

## 回归 / Regression

DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · ModelScope 1.40.3 · datasets 2.14.4 → 4.0.0 · local corpus

| 范围 / Scope | pytest |
|---|---|
| 基线复现 / Base reproduction | `4 failed, 2 passed in 4.08s` |
| 修复及相关测试 / Fix and related checks | `6 passed in 5.41s` |

从 `doc` 根目录运行以下命令，可复现故障并验证修复。两次运行的测试范围可在[清单](../repro/cases.json)中按 `B53` 核对。

Run from the `doc` checkout to reproduce and verify. Look up `B53` in the [manifest](../repro/cases.json) for the exact tests on each side.

```bash
python docs/bugfixes/repro/with_services.py B53
```

以下为修复分支的 pytest 命令，需先配置上述环境和相应服务。 / The underlying command runs on the fix with the listed environment and services active.

```bash
"$DF_B53_PYTHON" -B -m pytest -q -ra --tb=short -p no:cacheprovider test/cpu_only/test_dataset_versions.py
```

## 变更文件 / Changed files

- [`requirements.txt`](https://github.com/QIW9/DataFlow/blob/5a84459277ade7706e6d9c5cd85cac790115d9a3/requirements.txt)
- [`test/cpu_only/test_dataset_versions.py`](https://github.com/QIW9/DataFlow/blob/5a84459277ade7706e6d9c5cd85cac790115d9a3/test/cpu_only/test_dataset_versions.py)
