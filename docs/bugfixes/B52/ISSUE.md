# B52 · 环境诊断命令重定向失败，交互输出又误报版本

**Redirecting dataflow env fails and the torchvision version is incorrect**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [PR 文稿 / PR draft](PR.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 优先级 / Priority | P3 |
| 复现基线 / Reproduced on | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 环境 / Environment | DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · POSIX PTY · stdout pipe · torch 2.7.1+cpu · torchvision 0.22.1+cpu |
| 回归用例 / Regression | [`test/cpu_only/test_env_diagnostics.py`](https://github.com/QIW9/DataFlow/blob/7cf085217a78c03bfd286d74bc3554bcf22a8922/test/cpu_only/test_env_diagnostics.py) |

## 复现步骤与实际结果

将 `dataflow env` 输出重定向到文件时报终端设备错误。在伪终端运行能成功，却把 torchvision 显示成 torch 的 `2.7.1+cpu`，实际安装的是 `0.22.1+cpu`。

### 预期结果

终端和重定向环境都应可用，两个包的版本应与实际安装信息一致。

## Steps and observed behavior

Redirect `dataflow env` to a file and it fails with a terminal ioctl error. A pseudo-terminal succeeds but reports torch's `2.7.1+cpu` for torchvision, whose installed version is `0.22.1+cpu`.

### Expected behavior

Both terminal and redirected runs should succeed and report the installed versions of the two packages separately.

## 基线复现 / Baseline replay

仅将该分支的新增回归测试复制到临时基线目录，业务代码保持基线版本。请先按[环境说明](../VERIFICATION.md)准备，再从 `doc` 根目录运行。

Copy only the new regression test to a temporary export of the base. The application code stays at the base revision. Prepare the [environment](../VERIFICATION.md) and run from the `doc` checkout.

```bash
python docs/bugfixes/repro/with_services.py B52 --stage base
```

实际失败用例及 pytest 摘要如下。复现脚本核对这些失败项，符合预期时自身返回成功。

The following test IDs failed on the base. The wrapper succeeds when pytest reproduces this failure set.

```text
test/cpu_only/test_env_diagnostics.py::test_environment_report_can_be_redirected[False]
test/cpu_only/test_env_diagnostics.py::test_environment_report_can_be_redirected[True]
2 failed in 4.92s
```
