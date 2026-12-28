# 合并与验证 / Combining the fixes

[返回索引 / Index](README.md) · [环境与复跑 / Verification](VERIFICATION.md) · [分支及提交 / Branch manifest](branches.csv)

## 选择单项 / Reviewing one fix

每个 `fix/bNN-…` 分支都基于 `3de520793fcf650d92444a3ab61b080a47891042`。B02、B04、B06、B10、B12、B14、B29、B35、B36 各含一次补充提交。单独采用这九项时，请合入相应分支的完整变更。只摘取最新提交会漏掉首次修复。合入多个分支前，先在独立工作目录中试合并。`doc` 不参与产品代码合并。

Each `fix/bNN-…` starts at `3de520793fcf650d92444a3ab61b080a47891042`. B02, B04, B06, B10, B12, B14, B29, B35 and B36 each include a follow-up commit. Take the complete branch diff for these nine. Cherry-picking only the last commit misses the original fix. Try combinations in a separate worktree first. Keep `doc` out of application merges.

以下只读示例显示 B02 的完整差异。 / This read-only example shows the full B02 change.

```bash
base=3de520793fcf650d92444a3ab61b080a47891042
git diff "$base" 449b476b8804f86771d3745d7207dfc99efa3762
```

## 冲突与处理 / Merge resolutions

本地按编号合并了两次。首次合并后再依次纳入 B29、B35、B36、B02、B04、B12、B10、B14、B06 的补充提交。第二次在从 GitHub 重新克隆的仓库中直接合并清单里的 55 个最新提交。两次均有以下 7 个分支发生冲突，解决后生成相同的 Git 文件树。冲突位置会受基线与顺序影响，请逐项保留对应行为与测试。

We merged the branches twice in numeric order. The first pass incorporated follow-ups for B29, B35, B36, B02, B04, B12, B10, B14 and B06 after the initial merges. The second pass used all 55 final branch tips in a fresh GitHub clone. The same seven incoming branches conflicted on both passes. Both resolutions produced the same Git tree. Conflict locations may vary with the base and order. Preserve each behavior and its tests.

[B06](B06/PR.md) 和 [B14](B14/PR.md) 分别包含相同的行偏移辅助函数，两个分支都能独立运行。合并后让文件分批、包装器切片和 Ray 工作组共用同一计算方式。

[B06](B06/PR.md) and [B14](B14/PR.md) each include the same row offset helper so they work independently. Merging the two leaves one calculation shared across file batches, wrapper slices and Ray groups.

**B09 还有一处 Git 未提示的改动。** `dataflow/utils/jsonl_reader.py` 的 `read_jsonl_frame` 需要先跳过空行，再按 `len(rows) == batch_size` 输出整批，最后输出余下记录。这会保留 B03 的续跑语义。只解决 `storage.py` 中标出的冲突会使含空行文件的批次边界再次错位。

**B09 also needs an edit outside Git's conflict markers.** In `read_jsonl_frame` in `dataflow/utils/jsonl_reader.py`, skip blank lines, emit a full batch when `len(rows) == batch_size`, then emit any remaining rows at the end. This preserves B03's resume behavior. Resolving the marked conflict in `storage.py` alone can shift batch boundaries again on files with blank lines.

### `dataflow/utils/storage.py`

| 合入 / Incoming | 中文 | English |
|---|---|---|
| [B05](B05/PR.md) | 保留 CSV 表头对齐和 B03 的有效记录分批。B09 合入后不再需要 StringIO。 | Keep CSV header alignment and B03's logical batching. StringIO becomes unnecessary after B09. |
| [B08](B08/PR.md) | 按有效记录分批，在输出每批前按文件的字段并集对齐，数字形式的键保留为字符串。 | Batch by logical records, then align each chunk to the file's schema union, retaining numeric-looking keys as strings. |
| [B09](B09/PR.md) | 整表与分批统一走 `jsonl_reader.py` 的 `read_jsonl_frame`。解码前跳过空行，按有效记录达到批大小后调用 `records_frame`。保留 B03 的旧游标检查及 B08 的列对齐。 | Use `read_jsonl_frame` in `jsonl_reader.py` for whole files and chunks. Skip blanks before decoding, call `records_frame` at the logical batch size, retain the legacy cursor guard and align sparse columns. |
| [B10](B10/PR.md) | 保留 B09 的大整数读取和 B02 的路径校验。普通 JSON 的列式回退启用 `precise_float`，清洗时保留 pandas 缺失标记，写入统一使用 `_write_json`。 | Keep B09's integer reader and B02's path checks. Enable `precise_float` on the column-oriented JSON fallback and preserve pandas sentinels until `_write_json` encodes the output. |
| [B12](B12/PR.md) | 保留 B11 的快照复制与 B12 的待写集合和退出处理。显式刷盘与退出刷盘共用写入保护。 | Retain B11's snapshots and B12's pending-writer set and shutdown hooks. Keep output guards for explicit and shutdown flushes. |
| [B13](B13/PR.md) | 将 Parquet 递归列表恢复与已有 JSON 编解码辅助函数并列保留，在普通和延迟读取路径中调用。 | Retain recursive Parquet list restoration alongside the JSON helpers and call it in both regular and lazy readers. |

### `dataflow/operators/knowledge_cleaning/generate/mineru_operators.py`

[B29](B29/PR.md) 与 [B28](B28/PR.md) 修改了同一写入路径。抓取失败、正文为空或提取异常时记录错误并返回空路径。仅成功提取后才调用 `open_unique_output`，记录并返回最终文件名。不能让失败提示进入分块流程，也不能覆盖已有的同名文档。

[B29](B29/PR.md) and [B28](B28/PR.md) touch the same writer. Log failures and return an empty path on failed fetches, empty text or extraction errors. Only successful extraction calls `open_unique_output`. Log and return the actual filename. Keep diagnostics out of training chunks and preserve existing same-named documents.

### 任意两项的组合 / Pairwise combinations

对 55 个修复分支的最新提交，用 Git 2.43.7 的 `git merge-tree` 按两个方向检查了 1,485 对组合。其中 1,471 对能自动合并，反向合并也得到相同的文件树。下表列出其余 14 对。这里每次从两个独立分支开始，因此与上文按编号连续合并时的 7 次冲突分开统计。

Using Git 2.43.7 and `git merge-tree`, we checked all 1,485 pairs of final tips in both orders. The 1,471 clean pairs produced identical trees in either direction. The table lists the 14 conflicts. Each pair starts from two independent branches. The seven incoming conflicts above occurred during cumulative merges in numeric order.

其中 121 对修改了相同文件。107 对使用自动合并结果，14 对按下表处理。逐对导出独立文件树，在 Python 3.11 上运行双方各自的回归文件，121 对均通过。其余 1,364 对仅做双向 Git 检查。两项通过不能保证任意多项组合都兼容。

Of these pairs, 121 changed a common file. We exported the automatic results for 107 pairs and the resolutions below for 14 pairs. Both regression files passed together on Python 3.11 in each of those 121 trees. The other 1,364 pairs received the two-way Git check only. Larger combinations still need their own tests.

| 两分支 / Pair | 处理要点 / Resolution | pytest |
|---|---|---|
| [B02](B02/PR.md) + [B09](B09/PR.md) | 同时保留源文件保护和整数读取。 / Keep source guards and integer readers. | 30 passed, 2 warnings in 1.12s |
| [B02](B02/PR.md) + [B10](B10/PR.md) | 同时保留路径检查和 JSON 写入器。 / Keep path guards and the JSON writer. | 37 passed, 2 warnings in 1.11s |
| [B02](B02/PR.md) + [B13](B13/PR.md) | 同时保留路径检查和 Parquet 还原。 / Keep path guards and Parquet list restoration. | 26 passed, 2 warnings in 1.05s |
| [B03](B03/PR.md) + [B05](B05/PR.md) | 保留 `StringIO` 和 `csv` 两项导入。 / Retain both `StringIO` and `csv`. | 6 passed in 1.08s |
| [B03](B03/PR.md) + [B08](B08/PR.md) | 按有效行切批，整批和尾批都保留字符串键。 / Batch by record count and preserve string keys in full and partial batches. | 11 passed in 1.31s |
| [B03](B03/PR.md) + [B09](B09/PR.md) | 改用 `read_jsonl_frame`，在其中按有效行切批。 / Count logical records inside `read_jsonl_frame`. | 14 passed in 1.13s |
| [B03](B03/PR.md) + [B10](B10/PR.md) | 整批、尾批及整表均使用 `precise_float=True`。 / Use `precise_float=True` for full and partial chunks and whole files. | 21 passed in 1.14s |
| [B08](B08/PR.md) + [B09](B09/PR.md) | 用 `read_jsonl_frame` 读取并按文件的字段并集对齐。 / Read with `read_jsonl_frame` and align to the file-wide key set. | 17 passed in 1.27s |
| [B08](B08/PR.md) + [B10](B10/PR.md) | 同时设置 `convert_axes=False` 与 `precise_float=True`。 / Set both `convert_axes=False` and `precise_float=True`. | 24 passed in 1.25s |
| [B09](B09/PR.md) + [B10](B10/PR.md) | 保留整数读取与精确写入，列式回退也启用精确浮点。 / Preserve integers and precise output and use precise floats on column-oriented fallback. | 27 passed in 1.12s |
| [B09](B09/PR.md) + [B13](B13/PR.md) | 保留两种格式的独立读取函数。 / Keep separate readers for both formats. | 16 passed in 1.12s |
| [B10](B10/PR.md) + [B13](B13/PR.md) | 保留 JSON 编码器及 Parquet 还原。 / Keep JSON encoding and Parquet list restoration. | 23 passed in 1.13s |
| [B11](B11/PR.md) + [B12](B12/PR.md) | 同时保留快照、待刷盘集合及退出处理。 / Keep snapshots, pending writers and shutdown hooks. | 6 passed in 2.95s |
| [B28](B28/PR.md) + [B29](B29/PR.md) | 仅在提取成功后独占创建文件。 / Use exclusive creation only after successful extraction. | 6 passed, 1 warning in 15.39s |

单独合并 B03 和 B09 时还做了反向对照。仅恢复 B09 原来的 `jsonl_reader.py`，4 个续跑测试失败，另 10 项通过。按有效行修正后同组 14 项全部通过。验证包 `pairs/resolved/` 中的各补丁从表中左侧提交起算，包含右侧改动及冲突处理。只用于对应的两项组合。

As a control for B03 plus B09, we restored just B09's original `jsonl_reader.py`. Four resume cases failed and ten checks passed. Counting logical records restored all 14 passes. In the separate verification archive, each patch under `pairs/resolved/` starts at the left tip in the table and incorporates the right change and its resolution. It covers that pair alone.

## 合并版验证 / Combined-tree verification

- 文件树 / Git tree　`8ca80ce53244b7f42550a57a2a82631ba472d962`
- 与基线差异 / Diff against base　111 files, 3,845 insertions, 442 deletions.
- CI 测试选择 / CI selection `-m 'cpu or api'`　`1097 passed, 5 deselected, 23 warnings in 216.66s (0:03:36)`
- 扩大选择 / Extended selection `-m 'not gpu'`　`1101 passed, 1 deselected, 23 warnings in 235.86s (0:03:55)`
- 定向联合运行 / Joint targeted run　`304 passed, 3 warnings in 137.40s (0:02:17)`
- 本机多轮对话 / Separate loopback conversation　`1 passed in 18.33s`
- 从源码目录外测试已安装 wheel / Installed wheel outside the source tree　`41 passed in 33.68s`

上述 Python 3.11 各次运行的覆盖范围有重叠。合计收集 1,102 项，扩大选择后只剩 `test_remote_data_loader` 未选中。定向联合运行涵盖 B01–B53 中除 B14 外的测试、B54 相关文件和三项无标记的本机测试。B14 由完整 CPU/API 选择和独立分支的真实 Ray 进程验证。合并版只在本地生成，未推送合并分支。

These Python 3.11 test runs overlap. Of 1,102 collected cases, only `test_remote_data_loader` remained deselected in the extended selection. The joint run covers B01–B53 except B14, B54's related files and three unmarked local tests. Real Ray processes covered B14 in the full CPU/API selection and on its own branch. The combined tree stays local.

### 已安装包的端到端检查 / End-to-end checks of the installed wheel

在独立环境安装合并版 wheel。逐字节对照源码、打包内容和安装目录，52 个有改动的包内文件全部一致。在源码目录外执行了上面的 41 项测试，用 `dataflow init` 生成并运行了训练及多轮对话数据准备示例，随后使用原审查场景复核关键路径。

We installed the merged wheel in a separate environment. All 52 changed package files matched byte for byte across the source, wheel and installation. Outside the source checkout we ran the 41 checks above, initialized and ran both training and conversation preparation examples with `dataflow init`, then revisited the key original audit scenarios.

| 编号 / ID | 中文 | English |
|---|---|---|
| B01 | 8 线程访问 4 库各 2 张表。基线、B01 和合并版各跑三轮，独立客户端回查。基线每轮仅 20/80 读与 20/80 写正确。后两者每轮读写各 80/80 正确，关闭连接池后也能重新读取。 | Eight threads accessed two tables in each of four databases. An independent client checked three runs per revision. The base matched 20/80 reads and 20/80 writes per run. B01 and the combined wheel each matched 80/80 reads and 80/80 writes every time, including successful reads after closing the pools. |
| B01、B39 | 双向切换 ClickHouse 数据库，输出均只写入目标库。四行稀疏记录均可解析。 | Switching ClickHouse databases in either direction wrote only to the target. All four sparse rows parsed correctly. |
| B02 | 32 组原文件逐字节未变。15 组正常写入，17 组按预期拒绝，其中两组为延迟存储不支持的显式检查点。 | All 32 input files stayed identical. 15 writes succeeded and 17 were rejected as expected, including two unsupported explicit checkpoint requests with lazy storage. |
| B03 | 24 个子进程被 `SIGKILL` 中断后恢复。逐行核对 39,600 行的 ID、顺序和文本，已提交前缀保持不变。 | Resumed after killing 24 subprocesses with `SIGKILL`. Verified IDs, order and text across 39,600 rows and checked each committed prefix. |
| B04 | 18 种场景分别连跑三次，核对重算结果、冲突拒绝和新目录对照。 | Checked recomputation, conflict refusal and fresh destinations across 18 three-run scenarios. |
| B05 | 6 组 CSV 的三列均与表头对齐。 | All three columns matched the header in six CSV runs. |
| B06 | 逐字段比对直接调用、开缓存、关缓存的过滤和评估结果，错误行号均为 2、4。 | Every field agreed across direct, cached and uncached runs, including validation error rows 2 and 4. |
| B06、B14 | 外层每批 3 条、包装器每批 2 条、两个 Ray 副本每组 1 条。开关缓存的八条输出均与直接运行逐字段相同，错误分别指向逻辑行 2、4、6、8 和物理行 2、5、7、9。 | Tested outer batches of three, wrapper batches of two, and Ray groups of one across two replicas. All eight rows matched direct execution field by field with caching on and off. Error rows were 2, 4, 6, 8 and physical lines 2, 5, 7, 9. |
| B12 | 1、2、3 个延迟写入对象在正常退出和 `SIGTERM` 下的六组刷盘均通过。 | All six shutdown checks passed with one, two or three lazy writers on normal exit and `SIGTERM`. |

### 合并版跨版本运行 / Combined Python matrix

下表列出同一文件树在 Linux x86_64 上运行 `pytest -m 'cpu or api'` 的结果。3.11 对应上面的 CI 选择，其他三行来自在 GitHub 克隆中应用补丁后的独立工作目录。四次运行退出码均为 0。

The table reports the same tree under `pytest -m 'cpu or api'` on Linux x86_64. The 3.11 row is the CI selection above. The other rows ran in a separate worktree after applying the patch to a fresh clone from GitHub. All four commands exited with status zero.

| CPython | pytest |
|---|---|
| 3.10.22 | 1087 passed, 2 skipped, 5 deselected, 20 warnings in 200.64s (0:03:20) |
| 3.11.6 | 1097 passed, 5 deselected, 23 warnings in 216.66s (0:03:36) |
| 3.12.16 | 1097 passed, 5 deselected, 22 warnings in 249.24s (0:04:09) |
| 3.13.18 | 1097 passed, 5 deselected, 22 warnings in 255.65s (0:04:15) |

`pyproject.toml` 仅在 Python 3.11 及以上的测试依赖中声明 RayOrch。3.10 环境没有 Ray 和 RayOrch。`test/rayorch/test_compile_cpu.py` 整个模块在收集时跳过，另有 [B14](B14/PR.md) 的来源位置用例跳过。前者在其余版本包含 9 项测试，所以 pytest 报告 2 处跳过，而通过数少 10 项。本机模型服务统一使用 Python 3.11。

The test extra in `pyproject.toml` selects RayOrch for Python 3.11 and later. The 3.10 environment had neither Ray nor RayOrch. The module `test/rayorch/test_compile_cpu.py` skipped at collection and [B14](B14/PR.md)'s provenance test skipped at runtime. The module contains nine tests on the other interpreters, which explains the two skip reports and ten fewer passes. The local model services used Python 3.11 throughout.

### 选择范围 / Selected and deselected tests

用反向标记 `-m 'not cpu and not api' --collect-only` 核对了 5 个未选中项。三个未标记的本机测试在联合运行中通过，B55 在本机推理服务上单独通过。标注 `gpu` 的 `test_remote_data_loader` 单独在 CPU 上访问真实公共数据集，结果见下。B53 另用本机语料覆盖两种加载器。项目的 `pytest.ini` 还排除了若干脚本，不计入收集数。

The inverse marker selection `-m 'not cpu and not api' --collect-only` identified five deselections. Three unmarked local tests passed in the joint run, and B55 passed separately against the local model server. The remaining test, `test_remote_data_loader`, carries the `gpu` mark. It ran separately on CPU against public data as documented below. B53 exercised both loaders with a local corpus. Scripts excluded by the repository's `pytest.ini` are outside the collection count.

| 未选中项 / Deselected test | 实际处理 / Coverage |
|---|---|
| `test_copy.py::test_copy_methods` | 联合通过 / Joint run passed |
| `test_copy_weak_ref.py::test_custom_deepcopy` | 联合通过 / Joint run passed |
| `test_dataframe_col.py::test_dataframe_columns` | 联合通过 / Joint run passed |
| `test_API_conversations.py::test_openai_serving` | [B55](B55/PR.md) 本地 Qwen / Local Qwen passed |
| `test_remote_load.py::test_remote_data_loader` | 单独运行失败，停在 ModelScope / Separate run failed at ModelScope |

### 另行执行的公开数据测试 / Separate public dataset test

在基线、[B53](B53/PR.md) 和合并版三个 wheel 上，使用各自的临时空缓存、匿名访问和相同的 `test/cpu_only/test_remote_load.py`。三次退出码均为 1。以下是各阶段的实际结果。复跑脚本使用本机样本，默认不会发起这项公网测试。

We ran the same `test/cpu_only/test_remote_load.py` against three installed wheels in separate, initially empty caches without account credentials. All three runs exited with status 1. The replay scripts use a local corpus and omit this network-dependent test.

| 版本 / Wheel | `datasets` / `fsspec` | Hugging Face | ModelScope 1.40.3 |
|---|---|---|---|
| 基线 / Base | 2.14.4 / 2026.9.0 | `Invalid pattern` | 单独执行缺少 `LargeList` / Missing `LargeList` when run separately |
| B53 | 4.0.0 / 2025.3.0 | 7,473 行一致 / All 7,473 matched | 要求第三方脚本 / Requires third-party script |
| 合并版 / Combined | 4.0.0 / 2025.3.0 | 7,473 行一致 / All 7,473 matched | 要求第三方脚本 / Requires third-party script |

独立用 PyArrow 20.0.0 解码 `openai/gsm8k` 的 `main/train`，版本为 `740312add88f781978c0658806c59bc2815b9866`。B53 和合并版的输出逐条比对，顺序与字段值均一致。[B10](B10/PR.md) 会改变 JSON 空白，两个输出的字节摘要不同。`modelscope/gsm8k` 要求在本机运行第三方脚本，保持默认禁用，因此该来源未写出数据。B53 解决的是依赖兼容性。公开数据的可用性还取决于来源和用户的脚本执行设置。

We decoded `openai/gsm8k`, `main/train` at revision `740312add88f781978c0658806c59bc2815b9866` independently with PyArrow 20.0.0. Both outputs matched every record in order. The byte digests differ because [B10](B10/PR.md) changes JSON whitespace. The `modelscope/gsm8k` repository required local execution of a third-party script. This remained disabled and no ModelScope output was written. B53 addresses dependency compatibility. Public loading also depends on the source and local script policy.

## 可选离线补丁 / Optional offline patches

### 优先处理 B01–B06 / P0 only

两份补丁均基于同一提交，请在独立工作树中任选一份，避免叠加。仅合并 B01–B06 的版本有 11 个文件改动，增加 570 行，删除 34 行。按编号合并时需要处理一次 B03 与 B05 的导入冲突。以下命令从 `doc` 的根目录执行，运行前先按[复跑说明](VERIFICATION.md)完成环境、服务资源准备和激活。

Both patches start at the same commit. Choose one per new worktree. The P0 patch touches 11 files with 570 insertions and 34 deletions. Merging just B01–B06 in order required one import resolution between B03 and B05. Run these commands from the root of `doc` after [preparing the environment and assets](VERIFICATION.md) and activating the environment.

- 文件树 / Git tree　`f1b93b50ae4714b7a3c564df2a5527c51b270032`
- 六个回归文件 / Six regression files　`40 passed in 1.55s`
- Python 3.11.6 `cpu or api`　`848 passed, 48 deselected, 23 warnings in 101.20s (0:01:41)`
- 此组合尚未包含 B12，仍有[退出日志](SUITES.md)。 / This set excludes B12 and still emits the [shutdown diagnostic](SUITES.md).

```bash
base=3de520793fcf650d92444a3ab61b080a47891042
patch="$PWD/DataFlow-P0.patch"
printf '%s  %s\n' e422ee787ab00cb20b1d3683ea40ba11c499c16ded134530fb53eb093369645d "$patch" | sha256sum -c -
git worktree add --detach ../DataFlow-P0 "$base"
git -C ../DataFlow-P0 apply --index --check --whitespace=error "$patch"
git -C ../DataFlow-P0 apply --index --whitespace=error "$patch"
git -C ../DataFlow-P0 write-tree
python docs/bugfixes/repro/combined.py ../DataFlow-P0 --p0
```

### 全部 55 项 / All 55 fixes

随交付另附的 `DataFlow-combined.patch` 仅含 55 项修复及其测试，已按上述基线执行严格空白检查和 Git 文件树比对。若采用该补丁，请在新工作树中使用，避免再重复合入各单项分支。以下示例需在含有补丁文件的目录中使用相应的 Git 仓库，或将变量 `patch` 指向补丁的绝对路径。

The separately supplied `DataFlow-combined.patch` includes the 55 fixes and their tests. Its Git tree and strict whitespace checks were verified on the shared base. Use it in a new worktree and avoid applying individual changes a second time. In the clone, set `patch` to the absolute path of the downloaded file.

```bash
base=3de520793fcf650d92444a3ab61b080a47891042
patch="$PWD/DataFlow-combined.patch"
printf '%s  %s\n' 9bcfbd1e6118ef974e1bd0d13d72cfdced4fd1b57a8289a06ae4ff82c88ecbfc "$patch" | sha256sum -c -
git worktree add --detach ../DataFlow-combined "$base"
git -C ../DataFlow-combined apply --index --check --whitespace=error "$patch"
git -C ../DataFlow-combined apply --index --whitespace=error "$patch"
git -C ../DataFlow-combined write-tree
```

末行应输出上方 Git tree。该命令会在新工作树中暂存补丁，便于检查。 / The final line should print the Git tree above. The patch is staged in the new worktree for inspection.

## 合并版复跑 / Replaying the combined tree

在 `doc` 分支根目录按照[环境与复跑](VERIFICATION.md)完成 `setup.sh`、`source` 激活和 `assets.sh`。再按上节创建 `../DataFlow-combined` 并暂存补丁，或将路径替换为已经合并到相同文件树的工作目录。以下两条命令使用 CPython 3.11 和 B53 的修复依赖。

From the root of `doc`, complete `setup.sh`, activate with `source` and run `assets.sh` following the [environment guide](VERIFICATION.md). Prepare `../DataFlow-combined` with the patch staged as above, or use a checkout with the same merged tree. Both commands use CPython 3.11 with B53's fixed dependencies.

```bash
python docs/bugfixes/repro/combined.py ../DataFlow-combined
python docs/bugfixes/repro/combined.py ../DataFlow-combined --non-gpu
```

[复跑脚本](repro/combined.py)要求索引的文件树与上方哈希一致且没有未暂存的跟踪文件改动。它将该版本导出到临时目录，不复制未跟踪文件。每次运行都会启动并清理本机 ClickHouse 和模型服务，核对退出码、通过和未选中数量。两个选择分别预期通过 1,097 和 1,101 项。其他 Python 版本的结果见上表。

The [runner](repro/combined.py) checks that the index has the expected tree and there are no unstaged edits to tracked files. It exports this revision into a temporary directory, leaving untracked files behind. Each run starts and stops local ClickHouse and model services, then checks the exit status and counts of passed and deselected cases. The two selections expect 1,097 and 1,101 passes respectively. See the table above for other Python versions.
