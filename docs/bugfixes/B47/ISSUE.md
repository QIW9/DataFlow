# B47 · 扩展仓库开发安装正常，构建 wheel 后算子和提示消失

**Generated extension wheels omit operators and prompts**

[索引 / Index](../README.md) · [环境与复跑 / Setup and replay](../VERIFICATION.md) · [合并说明 / Integration](../INTEGRATION.md) · [PR 文稿 / PR draft](PR.md)

| 项目 / Item | 记录 / Record |
|---|---|
| 优先级 / Priority | P1 |
| 复现基线 / Reproduced on | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) · `3de520793fcf650d92444a3ab61b080a47891042` |
| 环境 / Environment | DataFlow 1.0.13 · Linux x86_64 · CPU · CPython 3.11.6 · uv 0.14.0 · setuptools · local wheel install |
| 回归用例 / Regression | [`test/cpu_only/test_extension_wheel.py`](https://github.com/QIW9/DataFlow/blob/82a31e6f4fcaa9e5695cceaa01e9f681a06eb5fd/test/cpu_only/test_extension_wheel.py) |

## 复现步骤与实际结果

执行 `dataflow init repo --no-input`，构建默认扩展的 wheel，安装后从扩展源码目录外运行自带的 `test_registed_op.py`。源码开发环境可注册，wheel 中却缺少算子等子目录。

### 预期结果

安装后的扩展应包含算子、提示和流水线，注册测试应能从源码目录外通过。

## Steps and observed behavior

Run `dataflow init repo --no-input`, build the generated extension wheel, install it and run its `test_registed_op.py` outside the scaffold source directory. Registration works in development, but the wheel omits operator subdirectories.

### Expected behavior

The installed extension must include operators, prompts and pipelines and pass registration outside the source tree.

## 基线复现 / Baseline replay

仅将该分支的新增回归测试复制到临时基线目录，业务代码保持基线版本。请先按[环境说明](../VERIFICATION.md)准备，再从 `doc` 根目录运行。

Copy only the new regression test to a temporary export of the base. The application code stays at the base revision. Prepare the [environment](../VERIFICATION.md) and run from the `doc` checkout.

```bash
python docs/bugfixes/repro/with_services.py B47 --stage base
```

实际失败用例及 pytest 摘要如下。复现脚本核对这些失败项，符合预期时自身返回成功。

The following test IDs failed on the base. The wrapper succeeds when pytest reproduces this failure set.

```text
test/cpu_only/test_extension_wheel.py::test_generated_extension_registers_from_wheel
1 failed in 3.57s
```
