# 合并与验证 / Combining the fixes

[返回索引 / Index](README.md) · [环境与复跑 / Verification](VERIFICATION.md) · [分支及提交 / Branch manifest](branches.csv)

## 选择单项 / Reviewing one fix

每个 `fix/bNN-…` 分支都基于 `3de520793fcf650d92444a3ab61b080a47891042`。B29、B35、B36 各含一次补充提交。单独采用这三项时，请合入相应分支的完整变更。只摘取最新提交会漏掉首次修复。合入多个分支前，先在独立工作目录中试合并。`doc` 不参与产品代码合并。

Each `fix/bNN-…` starts at `3de520793fcf650d92444a3ab61b080a47891042`. B29, B35 and B36 each include a follow-up commit. Take the complete branch diff for these three. Cherry-picking only the last commit misses the original fix. Try combinations in a separate worktree first. Keep `doc` out of application merges.

以下只读示例显示 B02 的完整差异。 / This read-only example shows the full B02 change.

```bash
base=3de520793fcf650d92444a3ab61b080a47891042
git diff "$base" 2876ac3c80a1d12ec7a22fc1b5f713b6525ebb31
```

## 冲突与处理 / Merge resolutions

按编号升序在本地临时目录试合并。首次合入下列 7 个分支时有冲突，涉及两个文件。之后再合入 B29、B35、B36 的补充提交。顺序或基线不同，实际冲突可能不同。每一项的检查都应保留。冲突不能直接整文件选取其中一方。

Local integration proceeded in numeric order. Seven incoming branches produced conflicts across two files. Follow-up commits for B29, B35 and B36 were then included. A different order or base can change the conflict set. Preserve each behavior and its test when resolving overlapping edits.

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

- 文件树 / Git tree　`7802c37cc2b08ef82fabe178828695d8979059d2`
- 与基线差异 / Diff against base　111 files, 3,659 insertions, 438 deletions.
- CI 测试选择 / CI selection　`1078 passed, 5 deselected, 23 warnings in 245.58s`
- 定向联合运行 / Joint targeted run　`285 passed, 3 warnings in 143.83s`
- 本机多轮对话 / Separate loopback conversation　`1 passed in 23.09s`
- 从源码目录外测试已安装 wheel / Installed wheel outside the source tree　`17 passed in 27.04s`

上述结果来自不同且有重叠的运行。联合定向测试涵盖 B01–B53 中除 B14 外的测试，加上 B54 相关文件。B14 由完整 CPU/API 选择和独立分支的真实 Ray 进程验证。另以 `dataflow init` 生成并运行训练和对话数据准备示例。整合测试完成后没有向远端添加合并分支。

These runs have overlapping coverage. The joint targeted run includes B01–B53 except B14 plus B54's related files. Real Ray processes covered B14 in the full selection and its independent run. The installed CLI also initialized and ran both data preparation examples. The combined tree is local only.

## 可选离线补丁 / Optional offline patch

随交付另附的 `DataFlow-combined.patch` 仅含 55 项修复及其测试，已按上述基线执行严格空白检查和 Git 文件树比对。若采用该补丁，请在新工作树中使用，避免再重复合入各单项分支。以下示例需在含有补丁文件的目录中使用相应的 Git 仓库，或将变量 `patch` 指向补丁的绝对路径。

The separately supplied `DataFlow-combined.patch` includes the 55 fixes and their tests. Its Git tree and strict whitespace checks were verified on the shared base. Use it in a new worktree and avoid applying individual changes a second time. In the clone, set `patch` to the absolute path of the downloaded file.

```bash
base=3de520793fcf650d92444a3ab61b080a47891042
patch="$PWD/DataFlow-combined.patch"
printf '%s  %s\n' 1db947964931cde793e5ba8573a555473dabc42f39100d197e95fcae91f2a904 "$patch" | sha256sum -c -
git worktree add --detach ../DataFlow-combined "$base"
git -C ../DataFlow-combined apply --index --check --whitespace=error "$patch"
git -C ../DataFlow-combined apply --index --whitespace=error "$patch"
git -C ../DataFlow-combined write-tree
```

末行应输出上方 Git tree。该命令会在新工作树中暂存补丁，便于检查。 / The final line should print the Git tree above. The patch is staged in the new worktree for inspection.
