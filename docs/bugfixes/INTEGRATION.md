# 合并与验证 / Combining the fixes

[返回索引 / Index](README.md) · [环境与复跑 / Verification](VERIFICATION.md) · [分支及提交 / Branch manifest](branches.csv)

## 选择单项 / Reviewing one fix

每个 `fix/bNN-…` 分支都基于 `3de520793fcf650d92444a3ab61b080a47891042`。B02、B04、B12、B29、B35、B36 各含一次补充提交。单独采用这六项时，请合入相应分支的完整变更。只摘取最新提交会漏掉首次修复。合入多个分支前，先在独立工作目录中试合并。`doc` 不参与产品代码合并。

Each `fix/bNN-…` starts at `3de520793fcf650d92444a3ab61b080a47891042`. B02, B04, B12, B29, B35 and B36 each include a follow-up commit. Take the complete branch diff for these six. Cherry-picking only the last commit misses the original fix. Try combinations in a separate worktree first. Keep `doc` out of application merges.

以下只读示例显示 B02 的完整差异。 / This read-only example shows the full B02 change.

```bash
base=3de520793fcf650d92444a3ab61b080a47891042
git diff "$base" 449b476b8804f86771d3745d7207dfc99efa3762
```

## 冲突与处理 / Merge resolutions

按编号升序在本地临时目录试合并。首次合入下列 7 个分支时有冲突，涉及两个文件。之后再合入 B29、B35、B36 及 B02、B04、B12 的补充提交。顺序或基线不同，实际冲突可能不同。每一项的检查都应保留。冲突不能直接整文件选取其中一方。

Local integration proceeded in numeric order. Seven incoming branches produced conflicts across two files. The follow-ups for B29, B35, B36, B02, B04 and B12 then merged cleanly. A different order or base can change the conflict set. Preserve each behavior and its test when resolving overlapping edits.

### `dataflow/utils/storage.py`

| 合入 / Incoming | 中文 | English |
|---|---|---|
| [B05](B05/PR.md) | 保留 CSV 表头对齐和 B03 的有效记录分批。B09 合入后不再需要 StringIO。 | Keep CSV header alignment and B03's logical batching. StringIO becomes unnecessary after B09. |
| [B08](B08/PR.md) | 按有效记录分批，在输出每批前按文件的字段并集对齐，数字形式的键保留为字符串。 | Batch by logical records, then align each chunk to the file's schema union, retaining numeric-looking keys as strings. |
| [B09](B09/PR.md) | 整表与分批统一走 `jsonl_reader.py` 的 `read_jsonl_frame`。解码前跳过空行，按有效记录达到批大小后调用 `records_frame`。保留 B03 的旧游标检查及 B08 的列对齐。 | Use `read_jsonl_frame` in `jsonl_reader.py` for whole files and chunks. Skip blanks before decoding, call `records_frame` at the logical batch size, retain the legacy cursor guard and align sparse columns. |
| [B10](B10/PR.md) | 保留 B09 的大整数读取和 B02 的路径校验。普通 JSON 的列式回退启用 `precise_float`，写入统一使用 `_write_json`。 | Keep B09's integer reader and B02's path checks. Enable `precise_float` on the column-oriented JSON fallback and use `_write_json` for output. |
| [B12](B12/PR.md) | 保留 B11 的快照复制与 B12 的待写集合和退出处理。显式刷盘与退出刷盘共用写入保护。 | Retain B11's snapshots and B12's pending-writer set and shutdown hooks. Keep output guards for explicit and shutdown flushes. |
| [B13](B13/PR.md) | 将 Parquet 递归列表恢复与已有 JSON 编解码辅助函数并列保留，在普通和延迟读取路径中调用。 | Retain recursive Parquet list restoration alongside the JSON helpers and call it in both regular and lazy readers. |

### `dataflow/operators/knowledge_cleaning/generate/mineru_operators.py`

[B29](B29/PR.md) 与 [B28](B28/PR.md) 修改了同一写入路径。抓取失败、正文为空或提取异常时记录错误并返回空路径。仅成功提取后才调用 `open_unique_output`，记录并返回最终文件名。不能让失败提示进入分块流程，也不能覆盖已有的同名文档。

[B29](B29/PR.md) and [B28](B28/PR.md) touch the same writer. Log failures and return an empty path on failed fetches, empty text or extraction errors. Only successful extraction calls `open_unique_output`. Log and return the actual filename. Keep diagnostics out of training chunks and preserve existing same-named documents.

## 合并版验证 / Combined-tree verification

- 文件树 / Git tree　`32de82fe6fa9ab3c987721d0a8563b037880bfd2`
- 与基线差异 / Diff against base　111 files, 3,755 insertions, 440 deletions.
- CI 测试选择 / CI selection　`1085 passed, 5 deselected, 23 warnings in 220.18s`
- 定向联合运行 / Joint targeted run　`292 passed, 3 warnings in 130.24s`
- 本机多轮对话 / Separate loopback conversation　`1 passed in 17.00s`
- 从源码目录外测试已安装 wheel / Installed wheel outside the source tree　`17 passed in 26.91s`

上述结果来自不同且有重叠的运行。联合定向测试涵盖 B01–B53 中除 B14 外的测试，加上 B54 相关文件。B14 由完整 CPU/API 选择和独立分支的真实 Ray 进程验证。另以 `dataflow init` 生成并运行训练和对话数据准备示例。整合测试完成后没有向远端添加合并分支。

These runs have overlapping coverage. The joint targeted run includes B01–B53 except B14 plus B54's related files. Real Ray processes covered B14 in the full selection and its independent run. The installed CLI also initialized and ran both data preparation examples. The combined tree is local only.

### 选择范围 / Selected and deselected tests

用反向标记 `-m 'not cpu and not api' --collect-only` 核对了 5 个未选中项。三个未标记的本机测试在联合运行中通过，B55 在本机推理服务上单独通过。仅标注 `gpu` 的 `test_remote_data_loader` 未运行，它会访问外部数据集。B53 另用本机语料覆盖两种加载器。项目的 `pytest.ini` 还排除了若干脚本，不计入收集数。

The inverse marker selection `-m 'not cpu and not api' --collect-only` identified five deselections. Three unmarked local tests passed in the joint run, and B55 passed separately against the local model server. The remaining test, `test_remote_data_loader`, carries the `gpu` mark and would contact external datasets. B53 exercised both loaders with a local corpus. Scripts excluded by the repository's `pytest.ini` are outside the collection count.

| 未选中项 / Deselected test | 实际处理 / Coverage |
|---|---|
| `test_copy.py::test_copy_methods` | 联合通过 / Joint run passed |
| `test_copy_weak_ref.py::test_custom_deepcopy` | 联合通过 / Joint run passed |
| `test_dataframe_col.py::test_dataframe_columns` | 联合通过 / Joint run passed |
| `test_API_conversations.py::test_openai_serving` | [B55](B55/PR.md) 本地 Qwen / Local Qwen passed |
| `test_remote_load.py::test_remote_data_loader` | 未执行远端路径 / Remote route untested |

## 可选离线补丁 / Optional offline patch

随交付另附的 `DataFlow-combined.patch` 仅含 55 项修复及其测试，已按上述基线执行严格空白检查和 Git 文件树比对。若采用该补丁，请在新工作树中使用，避免再重复合入各单项分支。以下示例需在含有补丁文件的目录中使用相应的 Git 仓库，或将变量 `patch` 指向补丁的绝对路径。

The separately supplied `DataFlow-combined.patch` includes the 55 fixes and their tests. Its Git tree and strict whitespace checks were verified on the shared base. Use it in a new worktree and avoid applying individual changes a second time. In the clone, set `patch` to the absolute path of the downloaded file.

```bash
base=3de520793fcf650d92444a3ab61b080a47891042
patch="$PWD/DataFlow-combined.patch"
printf '%s  %s\n' 9b98ecb955316240b365f903d0ec8aaea30771eaa8704a585898b38a77923256 "$patch" | sha256sum -c -
git worktree add --detach ../DataFlow-combined "$base"
git -C ../DataFlow-combined apply --index --check --whitespace=error "$patch"
git -C ../DataFlow-combined apply --index --whitespace=error "$patch"
git -C ../DataFlow-combined write-tree
```

末行应输出上方 Git tree。该命令会在新工作树中暂存补丁，便于检查。 / The final line should print the Git tree above. The patch is staged in the new worktree for inspection.
