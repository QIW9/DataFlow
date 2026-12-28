# B48 · 包元数据接受 Python 3.9，依赖解析实际失败

**Package metadata advertises Python 3.9 despite a 3.10 dependency floor**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [PR 文稿 / PR draft](PR.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 优先级 / Priority | P2 |
| 复现基线 / Reproduced on | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 环境 / Environment | DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · uv 0.14.0 · CPython 3.9.25 / 3.10.22 / 3.11.6 / 3.12.16 / 3.13.18 |
| 回归用例 / Regression | [`test/cpu_only/test_python_requires.py`](https://github.com/QIW9/DataFlow/blob/d46ac67c55a96bf0d0e7e48dd94c5cd03817a1d9/test/cpu_only/test_python_requires.py) |

## 复现步骤与实际结果

原始 wheel 的 `Requires-Python` 为 `>=3.7, <4`。在 CPython 3.9.25 的新环境安装，解析器随后发现 `math-verify` 要求 Python 3.10 或更高，依赖无法解析。

### 预期结果

项目应明确声明可安装的最低 Python 版本，并在该最低版本实际运行示例。

## Steps and observed behavior

The wheel advertises `Requires-Python >=3.7, <4`. Installing into a fresh CPython 3.9.25 environment fails when the resolver reaches `math-verify`, which requires Python 3.10 or later.

### Expected behavior

Declare the installable Python floor at package level and run the examples on that minimum version.

## 基线复现 / Baseline replay

仅将该分支的新增回归测试复制到临时基线目录，业务代码保持基线版本。请先按[环境说明](../VERIFICATION.md)准备，再从 `doc` 根目录运行。

Copy only the new regression test to a temporary export of the base. The application code stays at the base revision. Prepare the [environment](../VERIFICATION.md) and run from the `doc` checkout.

```bash
python docs/bugfixes/repro/with_services.py B48 --stage base
```

实际失败用例及 pytest 摘要如下。复现脚本核对这些失败项，符合预期时自身返回成功。

The following test IDs failed on the base. The wrapper succeeds when pytest reproduces this failure set.

```text
test/cpu_only/test_python_requires.py::test_wheel_python_floor
1 failed in 1.12s
```
