# DataFlow 1.0.13 端到端审查报告

**审查对象**　[OpenDCAI/DataFlow @ e3daeab](https://github.com/OpenDCAI/DataFlow/tree/e3daeabb1953fd0496546224918512dd4c072c87)　·　2026-12-28　·　Linux x86_64，CPU

## 结论与处置顺序

**优先修复会在任务显示成功后仍改变数据归属、数量或内容的路径。** 例如，两个库各有自己的输入，第二个库的清洗结果却写入第一个库。另一次，恢复任务返回成功，检查点也显示完成，但 1,800 条记录只剩 1,782 条。这些问题只看退出码和通过率很难察觉。

共 **55 组已复现的问题**，其中 P0 为 6 组、P1 为 27 组、P2 为 18 组、P3 为 4 组。另有 **11 项优化**，包括 5 项有计时与结果核对的性能改进，6 项有前后对照的配置与使用建议。每个编号的实际行为均经本地端到端验证。文末列出验证范围和复跑方法。

| 阅读目标 | 对应编号或章节 |
|---|---|
| 先确定哪些路径需要暂停使用，排查已有输出 | 第 1 节 B01–B06 |
| 文件读写、数据格式、断点与 Ray | 第 2 节 B07–B17 |
| 代码、推理与通用文本算子 | 第 3 节 B18–B26 |
| 知识库、外部文档、文本模型与视觉问答 | 第 4 节 B27–B37 |
| 数据库、向量查询与 Text2SQL | 第 5 节 B38–B46 |
| 安装、扩展包、CLI、示例和测试 | 第 6 节 B47–B55 |
| 性能实测，配置与使用边界 | 第 7 节 O01–O05，第 8 节 O06–O11 |
| 运行环境、测试结果、复现步骤和证据 | 第 9、10 节 |

| 优先检查的场景 | 端到端观测 | 已验证的控制条件或临时措施 |
|---|---|---|
| B01 同进程访问不同 ClickHouse 数据库 | B 的操作读写了 A，调换顺序后总是第一个库被写入 | 原版每个库单独启动一个新 Python 进程，两种顺序都写对库。先核对已有输出的实际归属 |
| B02 文件写入与同名路径 | 少一次 `step()` 会覆盖输入，输入与首步输出同名时正常执行也会改写原件 | 操作前调用 `step()`，保证输出路径与源文件不同。支持显式检查点的三类存储能提前拦截同名冲突 |
| B03、B04 断点续跑与目录复用 | 互换读取器少或重复 18 条，关闭再打开续跑可把 117 字节截到 68 字节 | 恢复时保持读取方式一致。重新计算用新目录，保留旧输出与清单供核对 |
| B05 流式生成 CSV | 第二行主键和金额交换，检查点正常提交 | 实测使用 `JSONLReadPolicy` 或物化读取均能按表头对齐 |
| B06 包装过滤器执行 | 批次文件只剩 2 行，最终文件仍有 4 行 | 对需删行的算子，直接执行过滤器得到正确的 2 行 |
| B30 模型失败重跑 | HTTP 405 或服务停机后写入空值，服务恢复也没有重新请求 | 保留源文件，在新目录重算。另测逐记录生成，失败重试能补齐两条结果 |

**排查存量数据时，先保留原件。** 比对源文件、目标库与检查点清单的对应关系，再按主键核对缺失、重复和关键字段，最后抽查外部文件内容、失败行与重试记录。仅核对总行数会漏掉字段对调和同名覆盖。不要直接在唯一的生产输出目录上反复切换恢复参数。

### 阅读方式

- 先列六组 P0，其余按模块归类。`P0` 表示建议阻断受影响路径上线，`P1` 表示可能污染或遗漏结果，`P2` 表示明确失败、兼容性或有条件的行为偏差，`P3` 表示诊断或易用性问题。优先级是本次工程判断，不代表发生频率。`O` 项单列配置和性能优化。
- 每一编号均有原版可观察结果及实跑对照，包括同批正反样本、配置切换、独立回读或实验副本。一个根因影响多种格式、多个算子或多个 Python 版本时合并计数。对没有统一业务定义的行为，单列为约定或边界，避免将策略选择算成缺陷。
- 源码路径默认从 `dataflow/` 起算，`仓库根` 表示例外。行号对应上方固定提交。证据包内 `scripts/` 存放执行脚本，`logs/` 存放日志和对照差异，`work/` 存放输入和结果。下文省略这三类前缀。日志首行或 `OUTPUT` 行末的目录名对应 `work/` 下同名目录，原始绝对路径可忽略。`CASE` 行是脚本读取结果后的记录。
- `src` 为原版，`control`、`indexed`、`opt`、`tiled` 是临时实验副本。在副本跑通的改动只用于验证原因或测量收益。所有修复建议及验收要求均供后续实施，本次未改项目业务代码。

## 1. 六项应优先处置的数据完整性问题

**四版本复核**　在 CPython 3.10.22、3.11.6、3.12.16、3.13.18 中，从源码目录外导入本提交构建的 wheel，逐一确认导入来自 `site-packages`。下列六组问题的主场景在四个环境中均复现。其中 B03 每个版本各做 12 次真实中断和重启。含空行、跨读法、未启用显式读取策略的两次分别得到 1,782 和 1,818 行，另外 10 次均为有序的 1,800 行。`wheel_p0.sh` → `wheel-p0.log`、`p0-3.*-*.log`，另见 `verify-wheels.txt`。分进程、同名输入、自动检查点中断、关闭批缓存等补测及实验副本对照在 3.11 上完成。

### B01 · P0　切换数据库后仍读写首个数据库

在本机 ClickHouse 创建两个独立数据库，各有同名 `items` 表。A 放 `(1, ORANGE)`，B 放 `(2, BLUE)`。先通过 `MyScaleDBStorage` 读 A，再读 B 并对 B 执行 `LowercaseRefiner`。用全新的原生客户端逐库查询输出任务，排除了检查结果复用了 DataFlow 连接的可能。

| 调用顺序 | 第二次应读 | 原版第二次实读 | 原版清洗结果实际位置 | 区分连接池后 |
|---|---|---|---|---|
| A → B | BLUE | ORANGE | A 有 orange，B 空 | A 空，B 有 blue |
| B → A | ORANGE | BLUE | B 有 blue，A 空 | B 空，A 有 orange |

直接向第二库 `write` 也返回 `Inserted 1 rows`，独立查询却只在第一库找到 `to_second`。`utils/storage.py:744–758,858,904` 的模块级 `myscale_pool` 只在首次调用创建。建议按连接目标、库和连接身份隔离并管理生命周期。验收应交叉执行两种顺序，同时核对目标库、未操作库及实际写入行。

**原版临时措施**　为每个库启动全新的 Python 解释器，每个解释器只操作一个库。用两种调用顺序各做一次同进程和分进程对照。分进程时，第一库均无新输出，第二库分别写出 `(2, blue)`、`(1, orange)`。同进程时均写错库。四次原始输入均未改变。实验没有复用已初始化连接池的父进程。

**证据**　`chtest.py`、`ch_ops.py`、`db_process.py` → `ch_forward.log`、`ch_reverse.log`、`db-{src,control}-{forward,reverse}.log`、`db_process.log`。查 `direct`、`second`、`after_lower` 与 `separate`。实测为 ClickHouse 原生接口，未连接托管 MyScale。

### B02 · P0　漏调 step 或输出路径与输入相同时覆盖源文件

用可丢弃的 JSONL 存一条 `{"id":1,"text":"TEMP"}`，构造 `FileStorage` 后直接 `write([{"text":"output"}])`。调用成功，重新打开**原输入路径**只剩 `{"text":"output"}`。按约定先调用 `step()` 时，源文件仍保留 TEMP，结果写入 `p_step1.jsonl`。实验副本在写前拒绝未初始化的步号，原件未变。

**同名路径补测**　将三条大写文本直接存入 `p_step1.jsonl`，把输出目录设为同目录、前缀设为 `p`。先调用 `step()` 再运行 `LowercaseRefiner`，原件从 `ROW 1` 至 `ROW 3` 变成了小写。换成 `input.jsonl` 作为输入，原件字节不变，输出正确。下表用“常规三类”指 `FileStorage`、`BatchedFileStorage` 和 `StreamBatchedFileStorage`。

| 操作 | 常规三类 | `LazyFileStorage` 显式刷盘后 |
|---|---|---|
| 直接写入，未调 `step()` | 输入变成一条替代记录 | 原件不变 |
| 手动调用 `step()`，首步输出与源文件相同 | 原件变成小写 | 原件变成小写 |
| 编译后按默认参数运行，同名 | 原件变成小写，只有旧式进度文件，无自动清单 | 同样变成小写，只有旧式进度文件 |
| 显式指定检查点目录及配置，同名 | 抛出路径冲突 `ValueError`，原件不变 | 报存储类型不受支持，原件不变 |
| 按约定调用，输入输出路径分开 | 手动、默认、显式三种方式均保留原件 | 手动、默认均保留原件。显式检查点仍报存储类型不受支持 |

**定位与验收**　`utils/storage.py:563–575,719,1094` 的初始步号为 −1，写入先加 1，绕过 −1 检查后命中指向源文件的第 0 步。延迟刷盘见同文件 404–426 行。`LazyFileStorage` 的显式检查点先被 `utils/pipeline_checkpoint.py:106–126` 的类型限制挡住，不能据此认为同名路径有保护。另一个入口在 `utils/pipeline_runner.py:54–62,181–192`。无清单且输出已存在时转入兼容执行路径，未执行 `utils/pipeline_checkpoint.py:138–143` 的冲突检查。建议在选执行路径和打开文件前同时校验步号与路径。验收要检查输入字节不变、无错误写入、合法第一步仍成功。

**证据**　`file_cases.py`、`formats.py`、`guards.py` → `file_cases.log`、`formats-src.log`、`control-file_cases.log`、`guards.log`。查 `no_step FileStorage`、`write_step FileStorage False` 和 `source`。补测 32 组，均保存 `before.jsonl` 用于字节比对。

### B03 · P0　含空行的 JSONL 跨读取方式恢复，丢行或重复

生成连续 ID 0–1799，在每个 `i % 4 == 1` 的记录前加一个空行。`LowercaseRefiner` 每批 5 条，显式指定相同检查点目录和 `checkpoint_config={"rev":1}`。父进程观察清单提交至少 18 批后向子进程发送 `SIGKILL`，记录退出码 −9、已提交字节及前缀，再用独立进程恢复。原始记录均命中第 18 批。

| 起始读取 → 恢复读取 | 已提交有效行 | 恢复后行数 | 接缝 ID | 结果 |
|---|---:|---:|---|---|
| 流式 → 流式 | 72 | 1,800 | 70, 71, 72, 73 | 正确 |
| 流式 → 物化 | 72 | 1,782 | 70, 71, 90, 91 | 少 72–89 |
| 物化 → 流式 | 90 | 1,818 | 88, 89, 72, 73 | 72–89 重复 |
| 物化 → 物化 | 90 | 1,800 | 88, 89, 90, 91 | 正确 |

四种恢复均退出 0，最终清单均为 `step=1`。去掉空行，四组都正确。保留空行并显式使用 `JSONLReadPolicy`，另四组也都正确，正确结果的 SHA-256 前 12 位均为 `2b3353847c00`。

**默认用法复核**　另用 3.11 wheel，不传检查点参数，仅调用 `forward(batch_size=7)`。1,500 行，给 `i % 11` 为 1、2、6 的记录加前置空行。自动清单提交 13 批后中止，流式已写 71 行，物化已写 91 行。流式切物化得到 1,480 行，接缝为 69、70、91、92。反向得到 1,520 行，接缝为 89、90、71、72。两次均成功提交。其他 10 组同读法、无空行或显式读取策略的对照均完整有序。丢失或重复的数量取决于提交时两种读法的行数差。

**定位与验收**　`utils/storage.py:1064–1070,1181,1275–1279` 与 `utils/pipeline_checkpoint.py:92–94,155–172,327–343`。流式 pandas 读取按物理行分块，物化按有效记录切片，清单仅依靠批号跳过已处理段，未区分这两种批号含义。建议统一记录边界，或绑定读取方式，在更换时先拒绝不兼容清单。恢复后完整 ID 序列、文本与全新运行应逐行一致。

**证据**　`restart.py`、`restart_policy.py`、`auto_resume.py` → `restart.log`、`restart_policy.log`、`auto_resume.log`。每组留有 `killed.json`、`prefix.jsonl`、最终清单（`state/manifest.json` 或 `.dataflow_checkpoint/manifest.json`）、`result.json` 和最终 JSONL。

### B04 · P0　关闭续跑重写文件后，旧清单能截断新结果

对同一输入、同一输出目录连续执行 `WordNumberFilter`。每次重新创建流水线，分别备份每轮结果和清单。

| 轮次 | 条件 | 落盘 | 清单记录 | 重新读取 |
|---|---|---:|---:|---|
| 1 | 默认续跑，`min_words=2` | 68 字节 | 68 | 仅 ID 2 |
| 2 | `resume_from_last=False`，阈值 1 | 117 字节 | 68 | ID 1、2 |
| 3 | 恢复第一轮设置 | 68 字节 | 68 | 返回成功，文件以 `"text":"ele` 结束，`JSONDecodeError` |

`FileStorage`、`BatchedFileStorage`、`StreamBatchedFileStorage` 全部复现。第二轮改换数据源内容、第三轮还原也会截坏文件。保持相同输入和设置时可正常回读。新目录重算正常，显式传入改变的 `checkpoint_config` 会拒绝变更。实验副本在旧目录拒绝第二轮覆写，第三轮仍是合法 ID 2。

**定位与验收**　`utils/pipeline_runner.py:181–192` 切到旧执行器后未同步原清单。`utils/pipeline_checkpoint.py:249–265` 将超出已提交长度的部分按未提交尾部截掉。建议为重算建立新的运行标识，原子作废旧清单，恢复前校验文件归属和已提交前缀。验收要同时保留真实崩溃后清理半写尾部的能力。实验的直接拒写仅用于验证原因。

**证据**　`reuse.py` → `reuse.log`、`control-reuse.log`，查 `change_min`、`change_source`、`same`、`explicit`、`fresh`。逐轮文件名为 `step-1.jsonl` 至 `step-3.jsonl` 及 `manifest-*.json`。

### B05 · P0　流式追加 CSV 时主键与金额写入错误列

将以下三行交给 `StreamBatchedFileStorage`，每批 1 行，执行 `LowercaseRefiner(input_key="text")` 并输出 CSV。输入只有 JSON 对象的键顺序不同。

```jsonl
{"id":1,"text":"ONE","amount":100}
{"amount":200,"text":"TWO","id":2}
{"id":3,"text":"THREE","amount":300}
```

文件表头为 `id,text,amount`，第二条数据却为 `200,two,2`。标准库 `csv.DictReader` 读回主键 200、金额 2，清单仍提交成功。另测第二批新增字段导致值无表头，缺失 `id` 时文本 `two` 进入主键列。对调顺序的样本改批大小为 2 或 3 后碰巧正确，不能据此保证其他数据安全。物化读取或显式读取策略在三类样本上均正确对齐。

**定位与验收**　`utils/storage.py:1103–1114,1181,1275–1279`。各批独立推断列后直接按本批顺序追加，只有首批写表头。建议在写入前固定列顺序，缺列补空，对额外列明确预扫描或拒绝。实验副本按表头重排修正了键顺序样本。验收覆盖三种变化和不同批大小，逐字段对照。

**证据**　`file_cases.py`、`formats.py` → `file_cases.log`、`formats-src.log`、`control-file_cases.log`。直接查看 `orderStreamBatchedFileStorage1/p_step1.csv` 及 `order-`、`extra-`、`absent-` 各目录。

### B06 · P0　BatchWrapper 会恢复已过滤掉的行

给 `ValidationFlagFilter` 四行真、假、真、假标记，`BatchWrapper(batch_size=2, batch_cache=True)` 的两个批文件分别只有 ID 1、3，最终 `p_step1.jsonl` 却包含全部 1–4。直接运行过滤器只留 1、3。换 `QAStructureSampleEvaluator`，第二批因上一批新增的列已存在而报 `Output fields must not overwrite existing columns`，无最终文件。

**关闭缓存复核**　`batch_cache=False` 时没有中间批文件，最终结果仍是全部 4 行，评估器仍报同一错误。直接执行评估器则完整写出 4 行，标记依次为真、假、真、假。

**定位与验收**　`wrapper/batch_wrapper.py:72–102` 从同一表切片，再按索引写回原表，没有删除已过滤行，列结构还会影响后续批。实验副本从稳定输入切批、收集各批真实结果后合并，两种算子均与直接运行一致。验收应比较最终记录序列和各批输出拼接结果，覆盖删行及新增列。

**证据**　`file_cases.py`、`guards.py` → `file_cases.log`、`control-file_cases.log`、`guards.log`。查 `filter_wrapper`、`wrapper_intermediates`、`qa_wrapper`，比较 `filter-`、`evaluate-` 下的 `off`、`on`、`direct` 三组结果。

## 2. 文件、流水线与分布式执行

本节的 `file_cases.py` 和 `formats.py` 还在 Python 3.10、3.12、3.13 的 wheel 环境运行。`replay/logs/matrix.log` 提供各版本摘要，可查看 `file_cases-3.*.log` 和 `formats-3.*.log` 逐项核对。对照副本只在 Python 3.11 验证。

### B07 · P1　全量过滤后，下游报错或继续暴露上轮结果

- 4 个空答案经过 `QAStructureSampleEvaluator → ValidationFlagFilter → QAMessagesGenerator`。第 2 步正确写出空文件，默认续跑下整表、物化分批、流式分批均在第 3 步报 `TrainingDataError: Required input column is missing`。关闭续跑后，两种分批方式返回成功但没有第 3 步文件。
- 验证旧文件影响时，先用两条双词输入运行 `WordNumberFilter(min_words=2) → LowercaseRefiner`，再以仅有 ID 3 的单词输入在同目录关闭续跑重算。两种分批方式都返回成功，第 1 步为空，第 2 步仍是旧 ID 1、2。这个场景即使不再恢复旧清单也会出现，与 B04 的截断条件不同。
- `utils/pipeline_checkpoint.py:344–352` 给算子传无列空表，`utils/training_operator_batch.py:6–12` 要求输入列。`utils/pipeline_runner.py:125–150` 在零批次时不会执行写入。建议持久化列信息，明确零行如何向下游传播。验收要求新目录和复用目录都发布本轮空结果，并保留对真正缺必需列的检查。

**证据**　`file_cases.py` → `file_cases.log`，查 `filter_all`、`filter_rerun`。对比 `empty*`、`rerun*` 中相邻步骤的文件与当前输入。

### B08 · P1　缺一个字段会使流式 QA 的结果取决于批大小

三行问答仅中间一条省略 `answer`。默认流式每批 1 条时整条流水线因缺列终止，改成 3 条后正常产出 ID 1、3。物化每批 1 条、显式 `JSONLReadPolicy` 流式每批 1 条也都正确隔离第 2 条。`utils/storage.py:1151,1181,1275–1279` 只根据局部记录推断列，`utils/jsonl_reader.py:122–127` 的显式策略使用统一列集。

**建议与验收**　使用声明的全局字段或预扫描得到的列集合。区分整份数据缺列与个别行缺值，在 1、3 两种批大小下比较错误行、有效行和输出顺序。证据见 `file_cases.py` → `file_cases.log` 的 `mixed_fields` 和 `mixed*/p_step3.jsonl`。

### B09 · P1　含空值的长整数列合并两个不同 ID

`9007199254740993`、`9007199254740992`、`null` 三行经过小写算子。整表读入时前两项已经都变为 `9007199254740992.0`，写回也相同。启用读取策略仍复现。无空值的两行、将 ID 存为字符串时均能区分。流式每批 1 条能区分，每批 3 条无法区分。

**定位与验收**　`utils/storage.py:603,705`、`utils/jsonl_reader.py:122,127,139`。需要在构建 DataFrame 和后续转换前保护可空整数列，避免先转浮点才指定类型。当前有超出精确表示范围的业务 ID 可用字符串。验收以逐个原始 ID 及空值一致为准，不能只比较输出行数。

**证据**　`formats.py`、`file_cases.py` → `formats-src.log` 的 `int null`、`int str` 和 `file_cases.log` 的 `numbers`，可直接读取 `null.jsonl` 与 `nullTrue/p_step1.jsonl`。

### B10 · P1　写 JSON 和 JSONL 将非零小数写成零

输入权重 `1.23e-11`、`0.1234567890123`、`0.1`，算子仅改变文本。读入值分别约为 `1.23e-11`、`0.1234567890123`、`0.1`，两个 JSON 格式落盘后为 `0.0`、`0.123456789`、`0.1`。CSV、Parquet 均保留这组已读入值。分批 JSONL 也观察到归零。

**定位与验收**　`utils/storage.py:723–725,1102` 调用 pandas 默认精度的 `to_json`。应提供精度约定和保真写入选项。用上下游允许的绝对、相对误差验收这组三种数值，并单独检测非零变零。此处测的是写入阶段，B09 在读入阶段已发生。

**证据**　`formats.py` → `formats-src.log` 的 `float`，`weights.jsonl` 与 `weights-{json,jsonl,csv,parquet}`，另见 `file_cases.log` 的 `numbers`。

### B11 · P1　LazyFileStorage 后一步改动了上一步缓存

`flush_all_steps=True` 时依次执行小写、去多余空格、`flush_all()`。原文 `HELLO   WORLD`，第 1 和第 2 步文件都成了 `hello world`。回到第 0 步读内存，本应大写的文本也已小写，磁盘源文件仍是大写。普通 `FileStorage` 的第 1 步正确保留 3 个空格，第 2 步保留 1 个。实验副本从缓冲区返回副本后同样正确。

**定位与验收**　`utils/storage.py:326–347,374` 返回的表与缓存共享可变对象。建议明确读写所有权并隔离已完成步骤，验证回看第 0 步、各步刷新和最后结果。实验证明了本例标量文本的隔离效果，未验证深层嵌套对象。

**证据**　`file_cases.py` → `file_cases.log`、`control-file_cases.log` 的 `step_contents`，对比 `inplaceLazyFileStorage` 和 `inplaceFileStorage`。

### B12 · P1　同进程多个延迟写实例收到 SIGTERM 时仅写出最后一个

子进程持有 1、2、3 个强引用，均已写入小写结果，启用 `save_on_exit`。父进程等到就绪标记后发送 `SIGTERM`，退出码 −15。每组只落盘 1 份，3 实例时仅有 `p2_step1.jsonl`。同样的实例数正常退出时依次写出 1、2、3 份。

**定位与验收**　`utils/storage.py:205–229` 每个实例各自注册同一信号处理器，最后一次注册覆盖先前注册。建议由统一退出入口管理仍有未刷数据的实例，或要求显式生命周期管理。验收覆盖正常退出和本次实测的 `SIGTERM`，不对 `SIGKILL` 承诺退出回调。

**证据**　`restart.py` → `restart.log` 的 `lazy normal`、`lazy term` 与 `lazy_{1,2,3}_{normal,term}` 中的实际文件。

### B13 · P1　Parquet 回读后，多轮对话、ShareGPT 和 Alpaca 历史被误拒

用中英文各一组 QA 经过 `QAMessagesGenerator`，落盘再用 `ConversationStructureSampleEvaluator` 校验。Parquet 读回的 `messages` 为 `ndarray`，两条均报 `invalid_type / Expected a list of messages`。JSONL 和 Pickle 都还原成列表，两条均通过。CSV、XLSX 在这组样本中变为字符串，未把平面格式的限制另算缺陷。

在独立 wheel 环境再让小写算子仅修改 `tag`，分别写出 JSONL 和 Parquet。每种训练格式各有 3 行，ID 2 为结构反例。用 PyArrow 独立解码验证，嵌套内容与原文相同。交给项目的结构评估器与过滤器，结果如下。

| 入口 | 直接 JSONL | 直接 Parquet | 将 Parquet 经 PyArrow 还原后写 JSONL |
|---|---|---|---|
| 多轮 `messages`、ShareGPT `conversations`、Alpaca `history`，三组独立执行 | 各留 ID 1、3 | 三组各报 3 个 `invalid_type`，都留下 0 行 | 各留 1、3，ShareGPT 和 Alpaca 转为消息后通过对话校验 |
| 偏好数据 `prompt/chosen/rejected` | 留 1、3 | 留 1、3 | 留 1、3 |
| Agentic RAG 多参考答案 F1 | 1、0、0.6667 | 1、0、0.6667 | 1、0、0.6667 |

**定位与验收**　`utils/storage.py:606,728` 与 `utils/training_data.py:121–125`、`utils/training_data_formats.py:49–53,69` 的列表类型约定不一致。建议在 Parquet 边界有条件地递归还原列表。验收要求消息角色、文本、顺序和校验结果等同 JSONL，真正的非法结构仍要拒绝。上表的转存仅验证这组输入。

**证据**　`file_cases.py` → `file_cases.log` 的 `nested`、`nested_io`，对照 `roundparquet`、`roundjsonl` 两步文件。`training_roundtrip.py` → `training_roundtrip.log` 的 15 组记录，`independent.jsonl` 为独立解码结果。

### B14 · P1　Ray 并行评估丢掉源位置，错误全部指向局部第 2 行

本机 Ray 启动 4 个逻辑 CPU，`RayAcceleratedOperator` 配 2 个副本，每组 2 条。输入 8 条 QA，偶数 ID 空答案，在物理第 3 行插入坏 JSON。启用 `JSONLReadPolicy`，比较整表和外层每批 4 条，两种外层配置的结果一致。

| 执行方式 | 无效 ID | 错误中的逻辑行号 | 原文件物理行号 |
|---|---|---|---|
| 串行 | 2、4、6、8 | 2、4、6、8 | 2、5、7、9 |
| Ray | 2、4、6、8 | 2、2、2、2 | 4 个均缺失 |

两种执行方式的顺序和有效标记一致。`rayorch/accelerated_op.py:53–56,281–301` 转为字典后在 worker 重建 DataFrame，`utils/training_operator_batch.py:51–61` 依赖的行偏移和来源属性没有带过去。建议随分组传递原位置，在结果中逐个核对 `row` 和 `source_location`。

**证据**　`ray_cases.py` → `ray_cases.log` 的 4 个 `CASE`，`bNone-ray*`、`b4-ray*` 中可逐行复核。此项来自成功执行的真实本地 Ray 作业。

### B15 · P2　更换输出格式后，同一份 Excel 输入无法读取

在仅装 wheel 默认依赖的独立环境和初始测试环境，运行仓库 `test/test_read_xlsx.py` 因没有 `openpyxl` 失败。补装 3.1.5 后该脚本可回读。再用同一份 Excel 含 A、B 两行做小写转换，输出 XLSX 成功得到 a、b，改为 JSONL 或 CSV 则报 `Unsupported file type: xlsx`。

**定位与验收**　`utils/storage.py:610` 误以 `self.cache_type` 判断输入。实验副本改用 `file_type`，三种输出均正确。应同时明确 Excel 可选依赖及安装提示，分别验证干净安装和已装依赖的跨格式处理。

**证据**　`cli.sh`、`file_cases.py` → `cli.log`、`xlsx.log`、`xlsx_ok.log`、`file_cases.log`、`control-file_cases.log` 的 `excel`。

### B16 · P2　编译时漏检列表形式的输入键

小写后接 `HashDeduplicateFilter(input_keys=["text","absent"])`。`compile()` 成功，执行已写出第 1 步才以 `KeyError: 'absent'` 终止。换成单个 `input_key="absent"` 在编译期就被拦截，还没有文件写入。`pipeline/nodes.py:59–73` 仅登记值为字符串的输入输出键。

**建议与验收**　按算子参数约定展开字段名序列，保留可选值 `None` 语义。实验副本使两种写法都在编译期失败。证据见 `file_cases.py` → `file_cases.log`、`control-file_cases.log` 的 `compile`，以及 `compileTrue/p_step1.jsonl`。

### B17 · P2　FileStorage.write([]) 访问空列表首项

正确调用 `step()` 后给 `write` 传空列表，`FileStorage` 报 `IndexError`，没有结果文件。相同接口下两种分批存储均成功写出可读为零行的 JSONL。非空字典列表在三者均成功且未改变源文件。`utils/storage.py:696–702` 未先验证长度就读取 `data[0]`。

**建议与验收**　明确空列表规范，统一生成空结果或给出明确参数错误。证据见 `formats.py` → `formats-src.log` 的 `write_step`。该项是直接 API 调用，B07 的零批次问题不依赖传入空列表。

## 3. 代码、推理与文本处理

### B18 · P1　代码算子遇到非默认索引会增行或把分数写到其他记录

取 `example/CodePipeline/code_input.jsonl` 前两条，补 ID 1、2，内容相同的三份 Parquet 仅行索引不同。每个算子均通过 `FileStorage` 独立读取，执行后重新解析 JSONL。

| 索引 | 原版 | 以真实索引回写的实验副本 |
|---|---|---|
| `[0,1]` | 5 个评估器均输出 2 行，自动生成代码过滤器留 ID 1 | 相同 |
| `[21,34]` | 5 个评估器均从 2 行变为 4 行，2 个空 ID。5 个过滤器留下 3 或 4 行，均含空 ID | 10 个结果逐条等同默认索引 |
| `[1,0]` | 自动生成代码的两行分数对调，`CodeAutoGeneratedFilter` 改留 ID 2 | 正确留 ID 1 |

**定位**　以下文件位于 `operators/code/`。共同问题是 `enumerate(scores)` 的位置整数被 `dataframe.at[idx, key]` 当作标签。

| 算子族 | 评估器，位于 `eval/` | 过滤器，位于 `filter/` |
|---|---|---|
| 自动生成 | `code_auto_generated_sample_evaluator.py:134` | `code_autogen_filter.py:112` |
| 长度 | `code_length_sample_evaluator.py:149` | `code_length_filter.py:78` |
| 文档质量 | `code_document_quality_sample_evaluator.py:261` | `code_doc_quality_filter.py:280` |
| 编码数据 | `code_encoded_data_sample_evaluator.py:158` | `code_encoded_data_filter.py:106` |
| 文本组成 | `code_text_composition_sample_evaluator.py:136` | `code_text_composition_filter.py:79` |

**建议与验收**　实验中将分数与实际索引配对。正式实现可按输入行位置整列赋值，验证评分不会增行，过滤后 ID 必须来自输入且分数逐行匹配。重复索引未在上述三组内验证。

**证据**　`index_matrix.py`、`make_code_control.py` → `index-src.log`、`index-indexed.log`、`index.diff`。`formats-src.log` 的 `code_index` 另含可手算的长短行对照。

### B19 · P1　普通列布局下，代码长度检查忽略 language

Python 和 HTML 各一条，仅含一行 1,101 字符。`lines` 与 `language` 为平级字段时，两条均得 0 分，过滤器全删。把内容列改名为 `custom` 仍然一样。将相同数据放进 `sample={"language":...,"lines":[...]}` 后，Python 得 0，HTML 得 1，仅保留 HTML，符合算子对 HTML 放宽限制的规则。

**定位与验收**　`operators/code/eval/code_length_sample_evaluator.py:79–101,124–126` 对非字典输入强制用 `unknown`。建议优先读嵌套语言，其次读同一行的显式语言列。验收要求两种表示在相同语言及阈值下分数相同。

**证据**　`operators.py` → `operators.log`，查 `code length`、`code filter`、`code extra`。当前可用实测通过的嵌套形式。

### B20 · P1　数学答案格式过滤器放行所有样本

`ReasoningAnswerFormatterFilter` 描述要求验证 `\boxed{}` 标记。输入 `\boxed{2}`、裸 `2`、空串、未闭合的 `\boxed{`、`null`、`No answer`，重读输出仍为 6 条，正例与 5 个反例均被保留。`operators/reasoning/filter/reasoning_answer_formatter_filter.py:15–19,73–78` 中校验逻辑被注释并固定返回真。

**建议与验收**　恢复格式解析，明确空值、空内容和未闭合括号的处理。在这组数据中应仅保留 ID 1。本项只检查格式。证据见 `operators.py` → `operators.log` 的 `format` 与 `format/{source,p_step1}.jsonl`。

### B21 · P2　推理类别统计遇到内置分类即报错

两条 `Algebra and Number Theory / Linear Algebra and Group Theory` 样本实际调用 `ReasoningCategoryDatasetEvaluator.run`，抛 `TypeError: list indices must be integers or slices, not str`。实验副本改用字典后真实返回一级计数 2、二级计数 2。该算子通过返回值提供统计。

**定位与验收**　`operators/reasoning/eval/reasoning_category_dataset_evaluator.py:52–62` 将 `output` 初始化为列表却用分类字符串赋值。应返回与接口一致的映射，按此输入核对两级计数。证据见 `operators.py` → `operators.log`、`control-operators.log` 的 `category`。

### B22 · P2　推理答案比对不能处理非连续整数索引

两条生成答案同为 `\boxed{2}`，标准答案分别为 1、2，使用 `ReasoningAnswerGroundTruthFilter(compare_method="exact")`。JSONL 正确留 ID 2，相同记录存为索引 `[21,34]` 的 Parquet 时以 `KeyError: 0` 中断。`operators/reasoning/filter/reasoning_answer_groundtruth_filter.py:75–80` 以位置数访问带标签的 Series。

**建议与验收**　使用位置访问或逐行成对遍历，在两种输入中均只留 ID 2。证据见 `operators.py` → `operators.log` 的 `truth None` 与 `truth [21, 34]`。

### B23 · P1　默认分段去重将不同短文本全部视作相同

`NgramHashDeduplicateFilter` 默认 `n_gram=3`、`diff_size=1`。按顺序输入“好、坏、红、绿、A、AB、CD、好”，原版只留下第一个“好”。普通 `HashDeduplicateFilter` 和短文本走整串比较的实验副本都留下前 7 种，去掉末条重复。

**定位与验收**　`operators/general_text/filter/ngramhash_deduplicate_filter.py:81–84` 整除得到长度 0，每段都是空串。应在文本短于段数时保留原内容参与比较，明确整除余数的处理。至少使本例保留 7 条且顺序不变。

**证据**　`operators.py` → `operators.log`、`control-operators.log` 的 `NgramHashDeduplicateFilter`、`HashDeduplicateFilter`。

### B24 · P1　CCNet 多字段去重拼接后丢失字段边界

`input_keys=["a","b"]`。第一行字段为 `("alpha","beta\nb:\ngamma")`，第二行为 `("alpha\nb:\nbeta","gamma")`，第三行重复第一行。`CCNetDeduplicateFilter` 只保留 ID 1，同一输入交给用数组表示字段的 `HashDeduplicateFilter` 保留 ID 1、2。两个业务字段在序列化时就已变为相同文本。

**定位与验收**　`operators/text_pt/filter/ccnet_deduplicate_filter.py:96–99` 直接拼字段名与换行，参考 `operators/general_text/filter/hash_deduplicate_filter.py:81–84` 的结构化编码。验收以能区分上述两对值、只删真正重复项为准。

**证据**　`operators.py` → `operators.log` 的 `multi` 及 `multiFalse`、`multiTrue` 两组文件。

### B25 · P1　句数过滤器漏识别中文句末标点

`SentenceNumberFilter` 明确列出 `。！？.!?`，默认至少 3 句。`甲。乙！丙？` 被删，保持汉字不变仅替换成 `甲.乙!丙?` 就通过。`One. Two! Three?` 也通过，单句对照被删。`operators/general_text/filter/rule_based_filter.py:89–94,112` 的正则只含半角句末符。

**建议与验收**　按公开规则支持中英文标点，用本组中英文三句和单句检查保留集合。证据见 `operators.py` → `operators.log` 的 `SentenceNumberFilter`，四行原文及结果均保存。

### B26 · P2　最短分块参数变更不影响短文档

`KBCChunkGenerator` 和 `KBCChunkGeneratorBatch` 都使用本地 MiniLM 分词器、块长 16、重叠 0。只有 `red apple` 的文件在 `min_tokens_per_chunk=1` 和 10 下均得到同一短块。两种输出形式分别回读了行内 `raw_chunk` 和外部 JSON 文件。

**定位与验收**　`operators/knowledge_cleaning/generate/kbc_chunk_generator.py:25–32,69–92` 及同目录 `kbc_chunk_generator_batch.py:26–33,72–94` 保存该参数，创建分块器时未使用。建议明确整篇不足下限时的例外规则并确保参数实际参与处理，两入口遵循相同规则。已验证的是这组短文档的行为。

**证据**　`operators.py` → `operators.log` 的 4 条 `chunk_minimum`。

## 4. 知识库、外部文件与真实模型调用

模型用例由本地 HTTP 服务执行真实推理。通过请求内容、响应条数、检查点及重新打开的文件判断行为。`model-calls.jsonl` 是应用层请求与响应，`model_server.log` 可核对 HTTP 状态码。模型回答本身是否符合常识不作为判据。

### B27 · P1　批量知识分块会把上一文档正文挂到下一文档

`KBCChunkGeneratorBatch` 读两个文件。首个 JSON 同时有 `text="red apple"`、`content="green grass"`，第二个只有 `source="blue sky"`。任务成功写出两个路径，重读第二个文件的 `b_chunk.json` 却是第一个文件的 `green grass`，两条记录表面上都有结果。

双字段文件后接正常 Markdown 会触发 `IndexError`，缺可识别正文字段后接正常文件则报长度不等。普通两个文本正常输出各自正文。`operators/knowledge_cleaning/generate/kbc_chunk_generator_batch.py:110–120,145–178` 对一个文件追加零至多个文本，却以文本位置回查文件。循环后的检查也未检出没有匹配字段的情况。

**建议与验收**　每个输入必须恰好对应一个文本槽位。实验按 `text → content → body` 的顺序择一，无支持字段时留空。三组异常样本不再串文或错位。正式实现也可明确拒绝不支持的结构，但不得给另一份文件写入错误正文。

**证据**　`operators.py` → `operators.log`、`control-operators.log` 的 `chunk_cross`、`chunk_two_fields`、`chunk_absent_field`，直接比对 `chunk_cross_files/{a.json,b.json,extract/b_chunk.json}`。

### B28 · P1　同名输出覆盖，多个路径最后指向同一份内容

四个入口都独立跑过，均重新打开产物核对。按同一类输出命名问题归组。

| 入口及定位，均位于 `operators/` | 触发条件与实际结果 | 对照 |
|---|---|---|
| `knowledge_cleaning/generate/kbc_chunk_generator_batch.py:171–178` | 同目录 `book.txt` 和 `book.md` 都指向 `book_chunk.json`，仅剩 blue sky | 保留扩展名后分别为 red apple 和 blue sky |
| `knowledge_cleaning/generate/mineru_operators.py:152–156` | 两个不同目录里的 `article.html` 转 Markdown 并分块，两个结果均为 blue hills | 使用 `green.html`、`blue.html` 时正文和下游分块分别对应 green、blue |
| `pdf2vqa/generate/pdf_merger.py:54–73` | 两条 `name=book` 的合并任务分别输入宽度 201 的 1 页 PDF 和宽度 202 的 2 页 PDF，两个结果重读页宽均为 `[202,202]` | 单一任务同时合并两份 PDF 得 `[201,202,202]`，输入均有效 |
| `core_text/generate/chunked_prompted_generator.py:148–155` | `book.txt`、`book.md` 获得不同的真实模型输出 ACTION、BEFORE，两个返回路径读到的都是 BEFORE | 换不同文件名，或在对照副本保留扩展名后，两份结果与各自模型响应一致 |

**建议与验收**　生成输出路径时引入稳定的文档 ID 或相对路径，并在写入前检查目标重复。仅保留扩展名无法解决跨目录同名。用上述四组复测，要求每条有效源记录的内容都能独立取回，重复目标要么消歧要么在覆盖前明确失败。

**证据**　`operators.py` → `operators.log`、`control-operators.log` 的 `chunk_collision`、`pdf_duplicate`、`pdf_control`。`kb_http.py` → `kb_http.log` 的 `unique`、`collision`。`model_more.py`、`check_inference_controls.py` → `model_more.log`、`compare-{src,control}.log` 的 `chunk-files`、`same_stem`。

### B29 · P1　抓取失败提示作为普通知识文档流入下游

在本机站点提供两个 HTML 和一个缺失路径，执行 `FileOrURLToMarkdownConverterLocal → KBCChunkGeneratorBatch`。站点记录到的 HEAD 响应依次为 200、404、200。本次抓取未取得正文，站点日志也没有 GET。转换器为三条输入都写出包含 `fail to fetch this url...` 的 Markdown，分块器又将错误提示全部写为 `raw_chunk`。用对应的有效本地 HTML 路径作对照，正确提取两份正文。

**边界与验收**　`operators/knowledge_cleaning/generate/mineru_operators.py:69–75` 在 `fetch_url` 没有返回正文时写入说明文字并返回成功路径。能确认的是失败内容进入语料，无法从 HEAD 状态推断抓取失败的具体原因。建议失败时返回结构化错误和空路径，验收要求错误提示绝不进入有效分块。

**证据**　`kb_http.py` → `kb_http.log` 的 `convert remote`、`chunks remote` 与 `remote/markdown/extract/`。

### B30 · P1　模型请求明确失败，改写步骤仍提交空值并跳过重跑

输入 `Blue cheese` 给 `PromptedRefiner`，用实际 HTTP POST 访问只接受 GET 的本地 `/health`，得到 405，客户端事件为 `status=failed, error_code=http_error`。原版把输出中的 `raw_content` 替换为 `null`，清单为 `step=1`。保持目录不变，改回可用的 `/v1/chat/completions`，没有新请求，仍是空值。磁盘输入原件未改动。

**同一地址停机与恢复**　另用两条输入，先验证本机 Qwen 实际返回两条非空回答，再停掉 HTTP 监听，执行任务，随后在相同端口、相同 URL 重新提供服务。全程未改输入或提示词。每个阶段都重新创建客户端和流水线。

| 原版路径 | 服务停机时 | 同一地址恢复后 |
|---|---|---|
| 改写，自动检查点，关闭或开启请求事件，各测一次 | 均提交第 1 步，输出两行 `null`。开启记录时两次均为 `connection_error` | 两组均无新请求，文件和清单逐字节不变 |
| 改写，显式检查点和配置 | 仍提交第 1 步，两次连接失败 | 无新请求，仍为两行 `null` |
| 改写，新输出目录 | 仅在恢复后运行 | 2 个请求，2 条非空结果，与停机前对照一致 |
| 独立的 `RecordedGenerationRunner` 生成任务 | 成功 0，失败 2，逐行保留失败原因 | `only_failed=True` 发出 2 次请求，成功 2，失败 0。再次重试 0 次请求，导出内容不变 |

逐记录生成会保留原文、另写生成列，适用于能改用该接口的任务。该对照验证了失败重试和输出顺序，未将其回答与原位改写按内容等同。

**定位与验收**　`operators/core_text/refine/prompted_refiner.py:81–100` 检查数量，未排除同长度的失败占位值。实验副本拒绝提交失败批，第一轮没有结果且清单为第 0 步，第二轮产生成功请求、非空结果并提交。建议保留原文与可重试状态或中止当前批，不能把明确失败的改写认作已完成。

**证据**　`check_inference_controls.py` → `compare-src.log`、`compare-control.log` 的 `http`，以及 `model_more.log` 的 `refine-http`。`service_recovery.py` → `service_recovery.log`，同一地址的独立请求记录在 `service-*/model-calls.jsonl`，另存各阶段清单、输出、失败记录与 `ledger/state/outcomes.sqlite`。

### B31 · P1　缺失文本被发送为字面量 nan

CSV 的空单元格和 JSONL 缺少的 `raw_content`，在 `PromptedGenerator` 中均触发三次真实请求，输入依次为 `Hello`、`nan`、`Bye`。`PromptedRefiner` 对缺值发出 `Repeat: nan`，输出原字段变成字符串 `"nan"`。同批真实空字符串反而被跳过。

**定位与验收**　`operators/core_text/generate/prompted_generator.py:71–76` 与 `operators/core_text/refine/prompted_refiner.py:72–77` 对 pandas 缺失值直接做真值判断并字符串化。实验副本只处理非空文本。生成组只发 Hello、Bye，原字段仍为空，改写组只发送 `Repeat: Hi`，缺失行与空字符串位置保留。建议明确区分缺值和用户真实输入的字符串。

**证据**　`model_cases.py`、`model_more.py`、`check_inference_controls.py` → `model_cases.log` 的 `missing csv/jsonl`、`model_more.log` 的 `refine-null` 和 `compare-{src,control}.log` 的 `missing-rewrite`、`missing-generate`。

### B32 · P1　读取错误文件与成功结果同名时，坏行证据被覆盖

两条有效文本中间插入坏行 `broken`。给 `RecordedGenerationRunner.run` 的成功输出与 `JSONLReadPolicy.errors_path` 传同一文件。报告仍记 1 条读取拒绝，模型处理了 2 条，最终错误文件里只剩 2 条成功答案。两个路径分开时，拒绝文件正确标出 `line=2, byte_offset=17, code=invalid_json`。

**定位与验收**　`utils/record_execution.py:34–45,68–72` 检查了成功输出、结果状态、输入和状态目录，但未把读取错误文件纳入校验。实验副本对冲突路径提前报错，模型请求为 0，独立路径仍正常。建议以解析后的实际路径统一核对，在产生请求和文件副作用之前拒绝冲突。

**证据**　`model_cases.py`、`check_inference_controls.py` → `model_cases.log` 的 `error_paths` 及 `compare-{src,control}.log` 的 `collision`。对照 `errors-{True,False}/errors.jsonl`。

### B33 · P1　自定义评分范围被内置 1 至 5 解析器截断

`PromptedFilter` 公开说明允许通过提示调整评分规则。用区间 `[6,10]`，提示要求输出 8，实际两次响应均为 `7`。7 本应落在区间内，`PromptedEvaluator` 却记 0，过滤后 0 条。对照提示要求 4，实际返回 4，在 `[1,5]` 下得 4 并留 1 条。判据使用服务端**实际返回值**。

**定位与验收**　`operators/core_text/filter/prompted_filter.py:40–56,89–99` 与 `operators/core_text/eval/prompted_eval.py:66–71` 的约定不同。应让解析器共享评分域，或在不支持该评分域时拒绝此配置。验收应检查区间内 7 分的结果，且不将无法解析的输出默认为有效 0 分。

**证据**　`model_more.py` → `model_more.log` 的 `eval-4`、`filter-4`、`eval-8`、`filter-8`，另可在 `model-calls.jsonl` 查到实际提示与输出。

### B34 · P1　模板缺字段策略失效，变量内容会被二次替换

| 实际输入 | 原版发往模型 | 实验副本 |
|---|---|---|
| `Title {a}. Body {b}` 仅绑定 a，`on_missing="raise"` | `Title Hello. Body {b}` | `KeyError`，0 次请求 |
| 同样输入，`on_missing="empty"` | 仍有 `{b}` | `Title Hello. Body ` |
| 模板 `{a} \| {b}`，值分别为 `literal {b}` 与 `literal {a}` | `literal literal {a} \| literal {a}` | 两值原样插入，各一次 |

普通 X、Y 正确。固定 `PYTHONHASHSEED=0` 使替换顺序可核对。`operators/core_text/generate/format_str_prompted_generator.py:43–53` 只传入已提供的键，`prompts/core_text.py:17–31` 据此判断缺失并循环替换。实验副本从模板解析字段、单次渲染。验收要核对真正的请求正文以及严格模式下 0 次调用。

**证据**　`model_more.py`、`check_inference_controls.py` → `model_more.log`、`compare-{src,control}.log`，查 `missing-raise`、`missing-empty`、`literal`。

### B35 · P2　FormatStrPromptedGenerator 默认构造方式不可用

仅传服务、再指定 `input_text="text"`，报 `Invalid prompt_template type: builtins.type`，0 次请求。显式传 `FormatStrPrompt()` 后确实发出 `world` 并成功写一条。`operators/core_text/generate/format_str_prompted_generator.py:22` 默认值为类，`core/prompt.py:63` 需要模板实例。

**建议与验收**　在初始化时构造独立默认模板。实验副本省略参数可正常运行，验收时默认与显式实例应具有相同的请求内容。证据见 `model_more.log` 的 `default`、`explicit` 及 `compare-{src,control}.log`。

### B36 · P2　单字符超过分块上限时无终止条件

`cl100k_base` 将 😀 编成两个 token `[76460,222]`。`ChunkedPromptedGenerator(max_chunk_len=1)` 处理仅含此字符的真实文本文件，出现 `RecursionError`，没有请求和输出。设为 2 立即完成一次模型调用并写出文件。`operators/core_text/generate/chunked_prompted_generator.py:81–89` 对一个字符二分时中点为 0，右半段永远不变。

**建议与验收**　显式处理无法继续分割的字符，选择清楚报错或允许最小字符块。两组上限均须终止且不可破坏字符。证据见 `model_more.py` → `model_more.log` 的 `tokens`、`split-1`、`split-2`。

### B37 · P2　VQA 跳过空路径后无法对齐原始表

运行安装包初始化生成的 `playground/vqa.py`，将服务地址替换为本机 SmolVLM 端点。每个请求均实际解码图片推理，并以图片摘要对应响应。3 张样图全部有效时 3 次请求写出 3 行。将中间图片路径改为空字符串，另外 2 张已经得到响应，最终报 `Length of values (2) does not match length of index (3)`，没有结果文件。删除空行后 2 次请求写出 2 行。

**定位与验收**　`operators/core_vision/generate/prompted_vqa_generator.py:55–63` 跳过空输入却将紧凑结果直接赋给原表。建议保留有效位置并按原行回填，或在请求前拒绝无效数据。验收要求两张有效图片与各自响应一致，且空位置有明确定义。

**证据**　`vision.py` → `vision.log`，`full`、`blank`、`control` 三组下的 `playground/observed.json`、`run.log`、`cache/vqa_step1.json` 和输入 `pic_path.json`。

## 5. 数据库适配器与 Text2SQL

本节 MyScale 适配器均使用本机 ClickHouse 25.8.12.129，`Memory` 表配真实连接和原生 SQL 回读。SQLite 使用 3.42.0，向量扩展为 sqlite-vec 0.1.9。跨库写错见 B01。

### B38 · P2　MyScaleDBStorage 默认分页为负偏移

新库插入 5 条记录，使用默认构造参数调用 `read("dict")`，实际 SQL 含 `LIMIT 10000 OFFSET -10000`，服务端返回 Code 440。仅改 `page_size=2` 仍出现 `OFFSET -2`。显式指定第 1、2 页，每页 2 条时本次得到 `[1,2]` 和 `[3,4]`。实验副本默认从 1 开始，默认读取取得全部 5 条。

**定位与验收**　`utils/storage.py:812–815,824–825,872` 使用从 0 开始的默认值和从 1 开始的偏移公式。应统一页码基准、校验无效值，并验证默认读取和第一页等价。本次只验证了该数据集的分页，未据此推断任意表的排序稳定性。

**证据**　`chtest.py` → `ch_forward.log`、`ch_reverse.log`、`control-ch_forward.log`、`control-ch_reverse.log` 的 `read`。

### B39 · P1　稀疏记录写入成功，但数据库里是非法 JSON

写入 `[{"id":1,"score":3},{"id":2}]`，返回 `Inserted 2 rows`。另开连接执行 `SELECT data, isValidJSON(data)`，第一条有效，第二条含 `"score": NaN`，有效性为 0。字段完整的记录为 1，两个库的调用顺序都测到了同样表现。

**定位与验收**　`utils/storage.py:906–917,937` 将字典列表转成表，再用默认允许非有限数的 JSON 写入。建议明确缺字段和空值语义，在序列化前处理缺失值，使用严格 JSON 校验。验收要求所有成功写入的行在服务端 `isValidJSON=1`。

**证据**　`ch_ops.py` → `db-src-{forward,reverse}.log` 的 `write flat` 和 `write sparse`。

### B40 · P3　连接池关闭后读抛出无关的 NameError

同一进程中先完成数据库读写，再 `pool.close()` 并读相同库，出现 `NameError: name 'ClickHousePoolError' is not defined`。关闭前正常取回行。`utils/db_pool/myscale_pool.py:13,87` 的异常定义在类内，抛出时直接按全局名称查找。

**建议与验收**　限定异常类型或上移到模块级，明确已关闭池是拒绝访问还是重新初始化。验收需能区分池关闭和正常空结果。证据见 `ch_ops.py` → `db-src-{forward,reverse}.log` 的 `first` 与 `closed`。

### B41 · P1　同名结果列覆盖，两个不同 SQL 被判等

在 `cars` 表对比以下查询。原生 SQLite 返回 `[(1,"A"),(2,"B")]` 与 `[(11,"A"),(12,"B")]`。

```sql
SELECT id AS id, name AS id FROM cars;
SELECT id + 10 AS id, name AS id FROM cars;
```

`DatabaseManager.batch_compare_queries` 在 SQLite 和 sqlite-vec 均返回 `equal=True`。仅将两条查询的第一列别名同步改为 `i`，两个连接器均返回 `False` 并指出实际差异。另一个含 NULL 的 `cities` 表也独立复现。

**定位与验收**　`utils/text2sql/database_connector/sqlite_connector.py:38–39` 和同目录 `sqlite_vec_connector.py:320–323` 使用 `dict(zip(columns,row))`，同名后列覆盖前列。应按列序保留完整数值，或为重复列生成可逆标识，比较端同时保留列重数。验收两种连接器的同名、异名对照和相同查询。

**证据**　`sql_cases.py`、`sql_extra.py` → `sql_cases.log` 的 `compare duplicate_col`、`sql_extra.log` 的 `duplicate sqlite`。原数据库 `demo.sqlite`、`sales.sqlite` 可独立查询。

### B42 · P1　合法 SQLite 表名和列名在生成提示或回放时丢失

建立普通表 `cities`、含空格的 `"sales details"` 以及保留字表名 `"order"`。普通查询通过 `SQLExecutionFilter`，其中 `SELECT price FROM "sales details"` 可执行。`Text2SQLPromptGenerator` 输出中有 `city` 的列定义，另外两表的 `product code`、`price`、`item` 列定义却缺失。将生成的建表和样例插入语句放入全新 SQLite 回放时，`product code` 未被引用，报 `near "code": syntax error`，普通表正常插入。

**定位与验收**　`utils/text2sql/database_connector/sqlite_connector.py:126,148,174` 在 PRAGMA 和 INSERT 构造时对标识符处理不一致。建议统一使用该连接器的标识符引用方法，并传播元数据读取错误。验收所有列出现在结构与提示中，样例语句能在新库逐条执行并还原原值。

**证据**　`sql_cases.py` → `sql_cases.log` 的 `schema`、`columns_in_prompt`、`replay sample`，对照 `db/demo.sqlite` 与 `direct/p_step2.jsonl`。

### B43 · P1　向量 SQL 中的转义撇号被直接送入嵌入模型

运行 `SQLExecutionFilter → DatabaseManager("sqlite-vec") → 本机 MiniLM → SQLite vec_distance_L2`。将同一个 SQL 字面量交给 SQLite 原生 `SELECT` 得到真实文本，对此文本和保留转义的字面值分别生成参考向量。三条查询都执行成功，三个向量长度均为 384。

| SQLite 解析后的文本 | 实际发送给模型 | 与正确文本向量的 L2 距离 | 与保留转义文本向量的距离 |
|---|---|---:|---:|
| `red car` | `red car` | 0 | 0 |
| `children's car` | `children''s car` | 0.167346 | 0 |
| `O'Brien visits` | `O''Brien visits` | 0.168521 | 0 |

**定位与验收**　`utils/text2sql/database_manager.py:85–88,391–400` 取出 `lembed` 参数的原始匹配文本，没有按 SQL 字面量语义还原。建议先按方言解析字面值，再送入模型及缓存。验收在相同模型下与原生文本的参考向量一致。本例测量了向量偏移，未据此声称具体检索排名变化。

**证据**　`sql_extra.py`、`sql_literal.py` → `sql_extra.log`、`sql_literal.log`、`model-calls.jsonl`，另存 `literal.sqlite`、`input.jsonl`、`p_step1.jsonl`、`distances.json`。

### B44 · P2　超时警告后仍等待并采用超时查询结果

为本地 SQLite 持有独占事务锁 6.2 秒，再从独立连接执行包含一条查询的 `SQLExecutionFilter`。`query_timeout=5`，日志出现 `Batch execution timed out`，实际 6.238 秒才返回，迟到记录 ID 0 仍被保留。无锁对照 0.009 秒同样保留 ID 0。第二环境复测锁场景约 6.24 秒。

**定位与验收**　`utils/text2sql/database_manager.py:111,181–215` 等待 futures 超时后只记警告，线程池退出仍等待，工作线程可继续更新结果。建议明确软告警和硬超时的区别。若要求硬超时，应使用连接器支持的终止机制并冻结已超时状态。验收既要看实际耗时，也要检查迟到结果不会被标成及时成功。

**证据**　`sql_extra.py` → `sql_extra.log`，查 `configured seconds`、`locked elapsed`、`unlocked elapsed`、`Batch execution timed out`。

### B45 · P2　SQL 列中一条空值使两个过滤器整批中止

在两条有效查询中间插入 `null`，`SQLExecutionFilter`、`SQLExecutabilityFilter` 都在预处理时报 `TypeError: expected string or bytes-like object, got 'float'`，没有输出。用非法字符串 `not a query` 替换中间值，两者均成功保留 ID 0、2。

**定位与验收**　`operators/text2sql/filter/sql_execution_filter.py:41–42`、同目录 `sql_executability_filter.py:23–24` 未判空就执行正则。建议先做类型检查，让无效行有明确拒绝原因，同时保留有效行。证据见 `sql_cases.py` → `sql_cases.log` 的 4 条 `null SQL`。

### B46 · P2　可选 evidence 字段在编译时被当作必需列

同一份只有问题、库 ID、SQL 与行 ID 的数据，直接运行提示生成器成功写出两行。放入 `PipelineABC` 按默认参数编译报缺 `evidence`，显式设置 `input_evidence_key=None` 后编译、执行均通过，写出两行。`operators/text2sql/generate/text2sql_prompt_generator.py:61,83` 运行时允许缺省值，`pipeline/nodes.py:59–70` 按字符串登记为必需字段。

**建议与验收**　区分可选输入与真正必需输入，保证直接调用和编译调用对缺失 evidence 行为一致。证据见 `sql_cases.py` → `sql_cases.log` 的 `compile False`、`compile True` 以及 `direct`、`compileTrue`。

## 6. 安装、扩展包、示例和测试

### B47 · P1　扩展仓库开发安装正常，构建 wheel 后算子和提示消失

在安装正式 wheel 的独立环境执行 `dataflow init repo --no-input` 生成默认扩展。从扩展目录外运行它自带的 `test_registed_op.py`，避免源码目录遮蔽安装包。

| 安装方法 | 新增算子 | 新增提示 | 进程退出码 |
|---|---:|---:|---:|
| 可编辑安装 | 2 | 1 | 0 |
| 原样构建并安装 wheel | 0 | 0 | 1，断言失败 |
| 仅调整子包发现后构建并安装 | 2 | 1 | 0 |

原 wheel 的 Python 文件清单仅有主包 `__init__.py` 和 `version.py`。`statics/scaffold/{{cookiecutter.repo_name}}/pyproject.toml:13–16` 显式只指定主包。实验用 `[tool.setuptools.packages.find]`、主包通配和 `namespaces=true` 恢复子目录。建议发布验收同时检查 wheel 文件清单和目录外注册结果。

**证据**　`extension.sh` → `extension.log` 包含配置差异、安装位置和归档清单，`scaffold-run-{editable,orig,fix}.log` 为真实自测输出。

### B48 · P2　包元数据接受 Python 3.9，依赖解析实际失败

仓库根 `pyproject.toml:13` 声明 `>=3.7, <4`。在新建 CPython 3.9.25 环境安装该提交构建的 wheel，解析器明确报告直接依赖 `math-verify` 需要 Python ≥3.10，无法完成安装。`requirements.txt:9` 包含 `math_verify`。3.10.22、3.11.6、3.12.16、3.13.18 均完成安装与训练数据示例。

**建议与验收**　对齐包元数据、依赖与文档的最低版本，并在声明的最低版本真实安装 wheel。已验证 3.9 失败和列出的四个版本成功，未对其他版本逐一实测。

**证据**　`pyversions.sh` → `pyversions.log`、`install-3.9.log` 以及各版本训练、对话示例日志。

### B49 · P2　发行包中的 Text2SQL CPU 示例在构造阶段失败

从 `dataflow init` 生成的 `cpu_pipelines/text2sql_pipeline.py` 加载 `Text2SQL_CPUPipeline`，传入已建好的本地 SQLite 目录和两条样本。原脚本退出 1，首个错误为 `unexpected keyword argument 'logger'`。仅移除 `logger`、`sql_execution_timeout`、`max_connections_per_db`、`max_workers` 四个构造参数后，执行过滤、提示生成、组件分类三步，结果两条均为 `easy`，退出 0。

**定位与验收**　`statics/pipelines/cpu_pipelines/text2sql_pipeline.py:93–102` 与 `utils/text2sql/database_manager.py:100–111` 签名不同步。建议按当前支持的配置更新示例，验证安装包初始化后无需手改即可产生第三步文件。移除参数只证明运行链路，未验证旧并发和超时参数的语义被保留。

**证据**　`sql_cases.py` → `sql_cases.log` 的 `example`，`original` 和 `constructor_control` 子目录保留真实脚本、日志和缓存。

### B50 · P2　中英文 README 的首个算子示例使用未定义的 self

从仓库根 `README-zh.md:200` 和 `README.md:242` 提取完整代码块，准备两条数学题，只把 API 地址换为本机模型服务。两段原脚本都报 `NameError: name 'self' is not defined`，均为 0 请求。分别将 `storage=self.storage.step()` 改为 `storage=storage.step()` 后，两段都退出 0，各产生 2 次真实请求并写出 2 条带 `solution` 的数据。

**建议与验收**　两种语言同步修正，直接提取代码块运行并回读结果。证据见 `model_cases.py` → `model_cases.log` 的 `doc`、`README*_False` 与 `README*_True` 文件夹。

### B51 · P2　init 帮助列出的选项成功退出却未初始化

在三个独立的空目录运行 `dataflow init --sub reasoning`、`--sub all`、`--sub base`。前两种打印初始化消息、退出 0、文件数均为 0，base 退出 0 并创建 133 个文件。帮助文本列出了这三种写法。`cli.py:230–244` 接受任意字符串，`cli_funcs/cli_init.py:37–44` 仅处理 base。

**建议与验收**　实现列出的子集，或只暴露确实支持的选择并以非零码拒绝其他参数。验收同时检查退出码及目录内容。证据见 `cli.sh` → `cli-help.log`、`cli.log`、`initbase.log`。

### B52 · P3　环境诊断命令重定向失败，交互输出又误报版本

`dataflow env > env_pipe.log 2>&1` 退出 1，提示 `Errno 25 / Inappropriate ioctl for device`。通过真实伪终端执行退出 0，却把 Torchvision 显示为 `2.7.1+cpu`。同一 Python 的安装元数据和冻结清单均为 `torchvision 0.22.1+cpu`，`2.7.1+cpu` 是 torch 的版本。

**定位与验收**　`cli_funcs/cli_env.py:22–23,78–80` 重复读取 torch 版本并直接取终端宽度。建议通过包元数据独立取版本，非终端环境使用默认宽度。验收要求 TTY 与重定向均成功且版本一致。

**证据**　`cli.sh` → `cli.log`、`env_pipe.log`、`env_tty.log`、`whl-freeze.txt`。

### B53 · P2　安装检查通过，两个数据集加载入口仍会失败

在 CPython 3.11 的默认 wheel 环境和对照环境中，`uv pip check` 均检查 223 个包并通过。用同一份 `train.jsonl` 通过三种入口执行 `ReasoningAnswerNgramFilter`。其中两行是正常问答，第三行是大量重复词。`FileStorage` 和 `LazyFileStorage` 各执行一次，后者显式刷盘。`hf:` 和 `ms:` 均调用真实加载器，第一组实验让它们读取同一个本地目录，排除网络变化。

| 数据源 | 初始环境 | 只换五个依赖版本后 |
|---|---|---|
| 直接读取 JSONL | 留 ID 1、2 | 留 ID 1、2 |
| `hf:<目录>:train` | `ValueError`，`**` 必须单独构成路径分量 | 留 ID 1、2 |
| `ms:<目录>:train` | `RuntimeError`，无法从 `datasets` 导入 `LargeList` | 留 ID 1、2 |

| 3.11 依赖 | 初始版本 | 对照版本 |
|---|---|---|
| `datasets` | 2.14.4 | 4.0.0 |
| `fsspec` | 2026.9.0 | 2025.3.0 |
| `gcsfs` | 2026.10.2 | 2025.3.0 |
| `dill` | 0.3.7 | 0.3.8 |
| `multiprocess` | 0.70.15 | 0.70.16 |

3.10 的这五项依赖与初始组相同，复现两种错误。3.12、3.13 与对照组相同，两种加载器都成功。五个环境共 30 条本地执行路径。对 3.11 的测试环境也改用这五个版本，三轮均为 797 项通过、48 项未选中。这里验证了组合有效，单个版本变更的效果未单独测量。

**公开数据复核**　再用仓库根 `test/cpu_only/test_remote_load.py:11–22,31–53` 的原始用例。3.11 初始环境在 Hugging Face 入口出现相同的路径错误，单独执行 ModelScope 入口复现 `LargeList` 错误。对照环境从 `openai/gsm8k` 的 `main/train` 读入并写出 7,473 行，逐条与独立 PyArrow 解码的原始 Parquet 比较，顺序和值全部一致。随后 `modelscope/gsm8k` 要求执行远程脚本，保持默认设置后停在此处，整例仍退出 1。未将此限制另计为缺陷，也未启用远程脚本。

**定位与验收**　`utils/storage.py:292–314,654–681` 调用两个加载器。仓库根 `requirements.txt:2,16,84` 缺少这组运行时兼容性约束。建议把兼容组合加入安装验证并用本地三行样本覆盖三种入口。公开站点验证单独执行，按来源记录状态。证据见 `source_env.sh`、`data_sources.py`、`source_tests.sh` → `data-versions.diff`、`data-sources.log`、`source-tests.log` 与 `loaders-*/{base,control}/public.json`。只保存公开数据的版本、摘要和检查结果。

### B54 · P3　提示词测试的四种参数组合缺少必需参数

用 `python -m pytest -m 'not (cpu or api)' --collect-only -q` 列出主环境未选中的 48 个用例。先单独执行其中 46 个无需外部数据和对话服务的用例，42 个通过，4 个失败。失败项均为 `OpMiddle` 的关键字调用，传入允许的两种提示词、自定义提示词和 `None` 时都报 `missing 1 required positional argument: 'x'`。

仓库根 `test/cpu_only/test_prompt_restrict.py:133–138,160–183` 中 `x` 为必需参数，位置调用已传 999，关键字调用遗漏。在临时测试副本仅为这一类补传 `x=999`，原 46 个用例全部通过。再将该模块整体标记为 `cpu`，用 CI 的 `cpu or api` 条件在同四个文件上执行，提示词模块全部 56 项通过，其余 3 项未选中。

**建议与验收**　补齐调用并让 CI 覆盖该模块，保留对错误模板类型的拒绝检查。故障在测试调用，生产装饰器保持原样。证据见 `selection_cases.py` → `excluded-collection.log`、`test-selection.log`，三份测试与日志位于 `selection-*/{original,argument,marked}/`。

### B55 · P3　多轮对话示例要求的环境变量与客户端默认值不同

仓库根 `test/test_API_conversations.py:5–15` 在开始时要求 `API_KEY`，`serving/api_llm_serving_request.py:28–34,68–73` 默认使用 `DF_API_KEY`。将示例的服务地址替换为本机 Qwen，保留测试原有的四条消息和断言，仅在子进程里设置无效占位值。本机服务不校验外部凭证。

| 版本 | 只设置 `API_KEY` | 只设置 `DF_API_KEY` |
|---|---|---|
| 示例逻辑 | 客户端报缺 `DF_API_KEY`，0 请求 | 示例提前报缺 `API_KEY`，0 请求 |
| 将检查和提示统一到 `DF_API_KEY` 后 | 示例提前报缺 `DF_API_KEY`，0 请求 | 1 次请求，测试通过 |

另做一组原示例同时设置两个变量的对照，1 次请求，测试通过。两次成功调用均按 `system → user → assistant → user` 的顺序收到四条消息，客户端打印内容与真实模型响应一致。请求中的模型名称沿用原示例，实际权重是 Qwen。未访问写在原示例中的外部对话地址。

**建议与验收**　统一变量名与说明，并让测试显式接收服务地址。只配置文档所需的一个变量应能完成多轮请求。证据见 `conversation_env.py`、`ol_local.py` → `conversation-env.log`，`conversation-env-*/observations.json`、`model-calls.jsonl`、`test-only.diff` 和每次 pytest 日志。

## 7. 五项已量化的性能优化

对同一批输入交错执行原版与实验副本，每一配置各启动 5 次独立 Python 子进程。第一轮正式记录为 `bench.log` 60 次、`sem-long.log` 与 `sem-short.log` 各 10 次，共 80 次。表中耗时为中位数，方括号内为最小至最大值。倍数按原版中位数除以实验中位数计算。峰值为每次进程 `ru_maxrss` 的中位数，单位 MiB，包含该子进程的导入和模型加载峰值，不含独立 HTTP 服务端。

计时从执行算子开始，到写出文件结束。QA 包括编译和执行，HTTP 项包括真实请求与模型服务等待，语义去重另记录含模型加载的 `inc_load` 统计。输入生成、Python 启动和结果核验不计入耗时。未清空操作系统页缓存。测量说明本机样本上的变化方向，不承诺生产提速比例。

| 编号与负载 | 原版秒 | 实验秒 | 倍数 | 峰值 MiB，原 → 实验 | 输出核对 |
|---|---:|---:|---:|---:|---|
| O01 物化 QA 1 万行 | 4.022 [3.948, 4.132] | 0.801 [0.792, 0.853] | 5.02× | 127.5 → 126.2 | 10,000 行，逐字节一致 |
| O01 物化 QA 2 万行 | 14.477 [14.024, 15.051] | 1.643 [1.550, 1.846] | 8.81× | 137.1 → 131.9 | 20,000 行，逐字节一致 |
| O02 代码长度过滤 3 万行 | 1.389 [1.368, 1.414] | 0.216 [0.214, 0.218] | 6.44× | 171.5 → 172.4 | 同样的 24,000 行 |
| O03 67 条文本嵌入 | 0.558 [0.537, 0.644] | 0.198 [0.194, 0.314] | 2.82× | 726.8 → 726.1 | 67 × 384，按误差核验 |
| O04 1 条失败请求，尝试 2 次 | 3.011 [3.010, 3.011] | 1.011 [1.010, 1.011] | 2.98× | 726.2 → 726.2 | 2 次失败、空结果一致 |
| O05 语义去重，长短混合 | 39.288 [39.057, 39.837] | 6.984 [6.973, 7.137] | 5.63× | 4,932.2 → 781.9 | 同样的 873 行 |
| O05 语义去重，全短文本 | 2.784 [2.744, 3.301] | 2.628 [2.601, 2.757] | 1.06× | 1,013.8 → 580.5 | 同样的 872 行 |

**独立复测**　在同一台主机另建两套环境，每套再执行 80 次，共核对 240 次计时的输出。两次复测的中位数如下。不同轮次的负载和页缓存可能不同，因此按同一轮内的原版和实验版比较。复测结果没有并入上表。

| 工作负载 | 第一次复测，原版 → 实验版（秒） | 第二次复测，原版 → 实验版（秒） |
|---|---:|---:|
| O01 物化 QA 1 万行 | 3.697 → 0.772 | 3.655 → 0.786 |
| O01 物化 QA 2 万行 | 13.520 → 1.547 | 13.187 → 1.555 |
| O02 代码长度过滤 3 万行 | 1.356 → 0.205 | 1.373 → 0.211 |
| O03 67 条文本嵌入 | 0.494 → 0.192 | 0.492 → 0.188 |
| O04 失败重试 | 3.010 → 1.010 | 3.011 → 1.011 |
| O05 语义去重，长短混合 | 38.728 → 6.941 | 38.026 → 6.821 |
| O05 语义去重，全短文本 | 2.700 → 2.576 | 2.688 → 2.566 |

O01 的流式对照在 1 万行时分别耗时 0.729 和 0.716 秒，在 2 万行时分别为 1.422 和 1.407 秒。O05 混合组峰值分别由 4,933.1 降至 783.9 MiB、由 4,934.6 降至 783.7 MiB。两轮中嵌入向量的最大绝对误差均约为 `1.416×10⁻⁷`。见 `replay/verify.txt` 与 `replay/final/verify.txt`。

### O01　每批只复制当前批次的来源位置

`BatchedFileStorage + JSONLReadPolicy → QAStructureSampleEvaluator`，每批 100。另插入 1 行坏 JSON，每 7 条有效 JSON 中有 1 个空答案。原版数据量翻倍，耗时由 4.022 秒升至 14.477 秒。`utils/storage.py:1064–1070` 切片及重置索引时，表属性仍挂有全量来源列表。实验先做浅副本去掉该属性，只给结果批次附当页位置。两种规模分别保留 1,429 与 2,858 条结构无效标记，均单独拒绝物理第 3 行的坏 JSON，所有 ID、逻辑行号、物理行号及主输出摘要一致。

**现成选项**　同样启用读取策略，使用原版 `StreamBatchedFileStorage`，1 万和 2 万行分别为 0.759 秒、1.492 秒，后者峰值 117.6 MiB。在该流水线可直接选用。对其他任务仍需核对算子是否依赖全局数据，切换读取方式时用新目录，见 B03。

**证据**　`make_opt.py`、`bench.py` → `experiments.diff`、`bench.log` 的 `policy` 30 次。来源错误记录包含实际路径，摘要相等指同一轮、同一输入目录下的主输出。

### O02　代码长度评估按列取值和写回

`operators/code/eval/code_length_sample_evaluator.py:124–126,146–149` 与 `operators/code/filter/code_length_filter.py:73–78` 逐行构造 Series 并逐单元赋值。实验仅遍历目标列，将分数字典一次构表并对齐原索引写回。输入每 5 条有 1 条超长，所有轮次保留同一批 24,000 个 ID，标记、分数、文件 SHA-256 一致，峰值上升约 0.9 MiB。

**验收与证据**　性能样本使用默认索引。另用 B18 的非默认索引验证正确性，避免从吞吐量推断索引行为。`make_opt.py`、`bench.py` → `experiments.diff`、`bench.log` 的 `code` 10 次，`formats-opt.log` 的 `code_index`。

### O03　支持批量输入的嵌入端点一次发送多条

`EmbeddingGenerator → APILLMServing_request → MiniLM`，1 个客户端 worker，未开启逐条事件记录。`serving/api_llm_serving_request.py:166–172,378` 附近的实验改为每批最多 16 条，按响应 `index` 恢复顺序并检查完整性。真实 HTTP 次数从 67 降到 5，分组为 16、16、16、16、3。共 67 条均输出 384 维，和首轮参考逐行比较，最大绝对差 `1.416×10⁻⁷`，最小余弦相似度 `0.9999999999996887`。文件摘要不同，不能宣称向量逐字节相同。

**验收与证据**　只对明确支持列表输入的端点启用，保留单条回退。原型没有覆盖批内部分失败和逐条事件记录。`make_opt.py`、`bench.py` → `experiments.diff`、`bench.log` 的 `embed` 10 次、`DIST`、`model-calls.jsonl`。

### O04　末次请求失败后跳过没有下一次重试的等待

对本机只支持 GET 的 `/health` 发出 POST，实际 HTTP 405。`max_retries=2`，无 `request_budget_seconds`，启用事件记录。`serving/api_llm_serving_request.py:225–234` 在 2 次失败后分别等待 1 秒和 2 秒。实验仅保留第一次和第二次之间的 1 秒。尝试数 2、`failed/http_error` 事件和落盘 `embeddings=null` 一致，每条减少约 2 秒。该项衡量失败路径，未外推到成功请求或带总预算的分支。

**证据**　`make_opt.py`、`bench.py` → `experiments.diff`、`bench.log` 的 `retry` 10 次，`model_server.log` 可核查 POST 405。

### O05　先分批编码，再对语义相似度矩阵分块

`SemDeduplicateFilter(eps=0.05)` 使用本地 MiniLM 权重。2,048 条文本，后半重复前半。混合组含 4 条加长记录，另有全短组。原版 `operators/general_text/filter/sem_deduplicate_filter.py:42–46,140–153` 整批编码并构造全量相似度矩阵。实验每 64 条编码、每 128 列一块计算，仍与所有更早的行比较。两项改动作为组合测量，不能把全部收益归给其中一项。

混合组峰值下降 **84.1%**，全短组下降 **42.7%**。全短组耗时只下降 5.6%，区间重叠，主要收益是节省内存。两组输入不同，873 和 872 不能跨组比较。每组内部原版与实验版全部 10 个输出 SHA-256 一致，ID 有序且都来自前半。比较次数最坏仍为二次量级，阈值边缘的浮点误差还需专门回归。

**证据**　`sem_bench.py` → `sem.diff`、`sem-long.log`、`sem-short.log`，两组均有原始数据、分轮文件、`seconds`、`inc_load` 和 `peak_mib`。

## 8. 六项经对照验证的配置与使用建议

以下结果受文档约定、业务定义或模型输入条件影响，未计入缺陷数。每个建议都实际运行了调整前后的路径。是否采用取决于业务希望保留什么数据。

### O06　续跑时显式绑定提示词和模型配置

两条输入每批 1 条。`PromptedGenerator` 构造时让本机 Qwen 只回答 A，首次发 2 个请求，结果 A、A。只改提示为 B，继续使用自动检查点和同一目录，0 个新请求，重读仍为 A、A。在新目录运行 B，2 个请求，结果 B、B。改用显式 `checkpoint_dir` 和 `checkpoint_config={"prompt": prompt}`，同目录将 A 改为 B，系统在请求前抛出 `ValueError`，提示更换检查点目录。

仓库根 `docs/resilient_jsonl_processing.md:109–115` 已说明构造器参数不会自动推断。`utils/pipeline_runner.py:181–192` 与 `utils/pipeline_checkpoint.py:155–172` 依赖调用方声明。建议把提示词、模型版本和解析规则版本纳入配置。改变这些设置后用新目录重算。本次直接验证的变化项是提示词。

**证据**　`model_cases.py` → `model_cases.log` 的 5 条 `resume_prompt`，对照 `run1`、`control`、`explicit` 的结果与清单。

### O07　需要全局去重时补一次跨批处理

按顺序输入 `one, two, one, three, two, three`。使用 `HashDeduplicateFilter` 经编译、执行、读取结果，再对每个产物追加一次整表去重。

| 首次处理 | 首次保留 ID | 再做整表去重 |
|---|---|---|
| 整表 | 1、2、4 | 1、2、4 |
| 物化分批或流式，每批 2 条 | 1 至 6 全部保留 | 1、2、4 |
| 流式，每批 3 条 | 1、2、4、5 | 1、2、4 |
| 流式，每批 6 条 | 1、2、4 | 1、2、4 |

仓库根 `docs/resilient_jsonl_processing.md:8,119–123` 明示不含全局去重。`operators/general_text/filter/hash_deduplicate_filter.py:77–94` 在本次调用的表内去重。数据放得进内存时，末尾整表处理在本例有效。最后一步仍需容纳全量候选集，本例没有验证超内存规模。

**证据**　`boundaries.py` → `boundaries.log` 的 `dedup`，比较各目录的 `p_step1.jsonl` 与 `final/p_step1.jsonl`。

### O08　严格判题时保留 SQL 结果的类型、空值和行序

用原生 SQLite 连接按顺序读取列名、类型和值，并与 `DatabaseManager.batch_compare_queries` 的实际结果比较。每一对查询两边都执行成功。

| 查询对 | 项目默认判等 | 按列名、类型、值和行序判等 |
|---|---|---|
| 两个相同查询 | 是 | 是 |
| 同两行分别按 ID 升序和降序 | 是 | 否 |
| `NULL` 与空字符串 | 是 | 否 |
| 整数 `1` 与字符串 `'1'` | 是 | 否 |
| 整数 1 与 2 | 否 | 否 |

`utils/text2sql/database_manager.py:283–303` 将空值归一为空字符串，其他值转成字符串，随后排序比较。建议按题目定义选择比较方式。需要校验排序时应在查询中明确 `ORDER BY`。这里检验比较策略，B41 涉及比较之前就已丢失列值。

**证据**　`sql_cases.py`、`boundaries.py` → `sql_cases.log` 与 `boundaries.log` 的 `compare`，`db/outputs.jsonl` 保留 SQL、两边原生值和判定结果。

### O09　按业务规则隔离空文本后再清洗

三条输入为 `HELLO   123`、`null`、`WORLD`。分别运行 `LowercaseRefiner`、`RemoveExtraSpacesRefiner`、`RemoveEmojiRefiner`、`RemoveNumberRefiner` 和 `TextNormalizationRefiner`，全部因中间的非字符串值而中止，前两者为 `AttributeError`，后三者为 `TypeError`。给各自的流水线先加 `ContentNullFilter`，五组都写出 ID 1、3。例如去多余空格组回读 `HELLO 123` 与 `WORLD`。

`operators/general_text/refine/` 下的 `lowercase_refiner.py:48`、`remove_extra_spaces_refiner.py:53`、`remove_emoji_refiner.py:66`、`remove_number_refiner.py:51`、`text_normalization_refiner.py:62` 都要求可处理的文本。前置过滤见 `operators/general_text/filter/rule_based_filter.py:290–310`。该方法会删行，需要保留全部 ID 时应另存拒绝记录。

**证据**　`operators.py`、`formats.py` → `operators.log` 的 `null` 与 `formats-src.log` 的 `null_control`，每组均有异常日志或第 2 步文件。

### O10　按实际分词器检查困惑度输入

在 CPU 上用 Qwen 运行 `PerplexitySampleEvaluator`。三条文本经同一个分词器得到 3、1、6 个 token，原始分数写出约 `63.1696`、`null`、`95.7373`。其中单 token 文本为 `hi`。另测包含空字符串和缺失值的两批，分别报 `RuntimeError` 和 `ValueError`。

`operators/text_pt/eval/perplexity_sample_evaluator.py:59–77` 使用因果语言模型的下一词预测损失。按本模型实际分词结果，先把少于 2 个 token 及缺失文本单独保存，送入模型的 ID 1、3 均写出有限分数，和原来两条有效分数一致。不要直接把本例的 token 阈值换成字符数，其他分词器或特殊标记策略应重新验证。

**证据**　`operators.py`、`boundaries.py` → `operators.log` 和 `boundaries.log` 的 `ppl`，`qwen-original.jsonl`、`qwen-quarantine.jsonl`、`ppl-raw` 与 `ppl-eligible`。

### O11　让多语言规则使用独立的标准化判定列

- `ColonEndFilter` 对“请回答：”、`Answer:`、以两个空格结尾的 `Answer:  ` 和“请回答。”保留 ID 1、3、4。判定列先去尾空白并将全角冒号映射到半角后，仅保留 ID 4。
- `CharNumberFilter(threshold=3)` 对 `AB`、`A B`、在 A 和 B 中间分别放全角空格、不换行空格、回车的 3 条文本及 `ABC`，原始保留 ID 3、4、5、6。若按“空白不计长度”处理，在判定列先用 `"".join(text.split())` 去掉 Unicode 空白，重跑只留 ID 6。

`operators/general_text/filter/rule_based_filter.py:54–55,1349–1352` 分别按半角冒号结尾、有限的空白字符集合判断。标准化只用于新增的 `check` 列，回读保留记录的 `text` 均与输入一致。仅在业务确实等同这些字符时使用这项配置。

**证据**　`boundaries.py` → `boundaries.log` 的 `colon`、`whitespace`，四组目录均保留 `input.jsonl` 和 `p_step1.jsonl`。

## 9. 环境、方法与覆盖范围

### 测试基线

基准是仓库提交 `e3daeabb1953fd0496546224918512dd4c072c87`，从 Git 归档生成隔离工作目录。源码测试、从本提交构建的 `open_dataflow-1.0.13-py3-none-any.whl`、改动对照使用分开的安装环境或导入目录。未从工作区未提交文件构建。这里的发行包指本地构建的 wheel，未对比 PyPI 的二进制归档。

| 环境 | 实测配置 |
|---|---|
| 主机 | TencentOS Server 4.4，Linux x86_64，AMD EPYC 9K65，16 个逻辑 CPU，约 30 GiB 内存，使用 CPU |
| 主环境 | CPython 3.11.6，uv 0.14.0，PyTorch 2.7.1+cpu，Torchvision 0.22.1+cpu，pandas 2.3.3，NumPy 1.26.4，PyArrow 20.0.0 |
| 存储与并行 | 真实文件系统，SQLite 3.42.0，sqlite-vec 0.1.9，ClickHouse 25.8.12.129，clickhouse-driver 0.2.11，Ray 2.61.0，RayOrch 0.1.2 |
| 生成、评估与向量 | Transformers 4.57.6，sentence-transformers 5.1.2。Qwen/Qwen2.5-0.5B-Instruct，sentence-transformers/all-MiniLM-L6-v2，HuggingFaceTB/SmolVLM-256M-Instruct。具体权重版本和文件摘要见 `frozen/revisions.txt`、`frozen/models.sha256` |
| 执行与回读 | 真实进程、磁盘、原生数据库连接、回环 HTTP。按案例检查清单进度、退出码、行数、ID、列值、错误位置、请求和响应、文件摘要、向量误差。输入来自合成数据、项目自带样本及 B53 的公开 GSM8K 训练集 |

### 项目自带测试与安装包

按仓库根 `.github/workflows/test.yml:82,89` 使用相同的测试标记。命令为 `python -m pytest -m 'cpu or api' -q -ra --tb=short`。每一行是一次独立运行，测试内容重叠，不将各行相加。未选中项不计入通过数。

| 环境 | 通过 | 失败 | 跳过 | 未选中 | 警告 | 耗时（秒） | 日志 |
|---|---:|---:|---:|---:|---:|---:|---|
| 3.11.6，初装 `.[test]` | 792 | 0 | 5 | 48 | 23 | 115.04 | `baseline.log` |
| 3.11.6，补齐依赖 | 797 | 0 | 0 | 48 | 23 | 107.52 | `retest.log` |
| 3.10.22 | 788 | 0 | 1 | 48 | 20 | 82.11 | `test-3.10.log` |
| 3.12.16 | 797 | 0 | 0 | 48 | 22 | 121.28 | `test-3.12.log` |
| 3.13.18 | 797 | 0 | 0 | 48 | 22 | 125.15 | `test-3.13.log` |

- 初装缺少 `openpyxl` 跳过 2 项，NLTK 停用词语料缺失跳过 3 项。补装 `openpyxl==3.1.5`、ClickHouse 驱动，固定 sentence-transformers，下载 `stopwords`、`punkt`、`punkt_tab`、`wordnet` 后复测。最终加装 sqlite-vec，`uv pip check` 检查 239 包通过。3.10 跳过的是需要 Python 3.11 及以上的 RayOrch 测试模块。3.9 见 B48。
- 同一主机上另建两套环境，初装时已有停用词语料可用，均为 795 项通过、2 项跳过。补齐依赖后四个版本的通过、跳过和未选中数与上表一致。按 3.10 至 3.13 的顺序，第一次复测耗时为 79.19、99.98、117.68、119.49 秒，第二次为 77.77、98.63、116.04、119.07 秒。见 `replay/logs/`、`replay/final/logs/` 中同名文件。部分 pytest 进程在成功汇总后还有延迟存储的退出日志报 `I/O operation on closed file`，堆栈对应 `atexit` 写日志，未把这一现象推断为数据丢失。
- 在另外一次复跑中观察到 Ray worker 异常退出及内存不足，先后有 4 和 9 个用例失败。资源恢复后同环境复测 797 项通过。另有模型脚本在资源紧张时超时，重新执行后验证通过。证据摘录见 `replay/retry-excerpts.txt`。这些运行未用于第 7 节的计时，未把机器负载计为项目缺陷。
- 另一次核心复跑在测试工具等待 `SIGTERM` 退出时超过 15 秒。将子进程的 `signal.pause()` 改为短间隔轮询，增加退出码检查和超时回收，再从空目录独立执行，354 次核心检查通过，B12 的落盘差异仍可复现。保留原脚本、超时日志、差异与两次成功复跑的摘要于 `replay/harness/`。超时本身未计为项目问题。
- 在单独的 wheel 环境，依赖检查 223 包通过。`dataflow init` 建立 133 个文件，其中 52 个为示例数据。初始化后的 `text_sft_filter`、`code_pt_filter`、`reasoning_pipeline`、`text_pt_filter`、`training_data_preparation`、`conversation_training_preparation`、`resilient_jsonl_processing` 七个 CPU 示例进程均成功退出。见 `whl.sh`、`replay/logs/whl-demo.log` 及 `whl-*.log`。Text2SQL 单独使用真实本地数据库测试，结果见 B49。

### 未选中的 48 项如何处理

对 3.11 补齐依赖的环境使用相反的筛选表达式列出全部 48 项，见 `excluded-collection.log`。下表均为额外运行，不能将其与 797 个通过项相加。

| 项目用例 | 数量 | 额外验证 |
|---|---:|---|
| 提示词限制、复制与 DataFrame 列 | 43 + 3 | 原始文件重跑有 42 项通过、4 项失败。仅修改测试调用后 46 项通过，见 B54 |
| 远程数据集，标记为 `gpu` | 1 | 实际调用链在 CPU 上执行。初始环境和依赖对照在不同加载阶段停止，见 B53 |
| 多轮对话 | 1 | 用本机服务替换硬编码地址，测试五种示例逻辑与环境变量组合，见 B55 |

三组补测均在三个独立环境运行。数据加载依赖对照的 `cpu or api` 复测分别为 106.61、105.82、107.00 秒，三轮均为 797 项通过、48 项未选中。`source-tests.log` 可核对测试汇总。B53 的公开数据测试依赖当时上游资源，不等同于所有远程数据源均可用。

### 为什么测试通过仍能复现这些问题

| 已有测试示例，路径从仓库根 `test/cpu_only/` 起算 | 该用例核对的行为 | 本次额外执行的路径 |
|---|---|---|
| `test_pipeline_enhanced_checkpoint.py:68–93` | 同一读取类中断、重启和基线一致 | B03 加入空行，在两种读法间切换，用系统信号中止子进程 |
| `test_storage_format_contract.py:68–90` | 同格式来源的批次正常追加 | B05 分别推断各批的 JSON 键，再用 CSV 表头重新解析 |
| `test_batch_wrapper_dummy_storage.py:43–72` | 批次乘法算子保持行数并新增列 | B06 过滤器会删行，严格评估器禁止覆盖输出列 |
| `test_hash_dedup_field_boundaries.py` | `HashDeduplicateFilter` 区分字段边界 | B24 对相同输入改用 `CCNetDeduplicateFilter` |
| `test_chunked_output_paths.py` | 多点文件名、文件夹和相对路径 | B28 加入同主名不同扩展名，核对两次真实模型回答和最终文件 |

这些是对具体用例的比较，不能据此断言整个测试库从未涉及相关功能。项目测试中含替身，`resilient_jsonl_processing` 示例自带 `DemoServing`，仅用于检查安装与运行。本文编号项均另走实际入口，未把模拟服务的回答用作模型证据。

### 模型环境与结论边界

- `ol_local.py` 用本机 Flask HTTP 端点接收 DataFlow 请求。聊天路由按聊天模板编码，Qwen 以 FP32 贪心生成，最多生成 64 个新 token。向量路由对实际文本执行 MiniLM 编码。`vision.py` 在本机解码传入的图片，用 SmolVLM FP32 实际推理，最长边设为 512，不分图，最多生成 15 个新 token。输入中的模型名用于兼容调用方，实际权重按路由固定。
- 本地服务只实现测试需要的接口，不代表所有云服务行为。故障场景使用实际 HTTP 非成功响应或停止并恢复本机监听。模型生成文字由实际响应决定，不对答案质量打分。未使用生产凭证、线上用户数据或付费模型 API。
- 覆盖的是上文指明的调用链及版本组合。未覆盖所有算子、GPU 或多机调度、Windows、macOS、真实托管 MyScale、外部商业模型、训练收敛及生产规模长稳运行。四版本复核的范围见第 1、2 节及 B53，其他真实模型和性能实验在 3.11 上完成。优先级可按项目的实际入口调整。

## 10. 复现步骤与证据索引

### 离线核对现有结果

证据包为 `DataFlow-e3daeab-evidence.zip`，SHA-256 为 `63b669236d06741c92ee22173cfe267a221f921fa2fc74604dbfd98e2d2ef430`。可在解压前运行 `sha256sum DataFlow-e3daeab-evidence.zip` 核对。

在解压后的证据包根目录执行。使用 Linux 的 `sha256sum` 和 Python 3.11 标准库即可，不需要安装 DataFlow，也不会重启服务。

```bash
sha256sum -c SHA256SUMS --quiet
python3 -B scripts/check_core.py .
python3 -B scripts/check_full.py .
python3 -B scripts/check_wheels.py .
python3 -B scripts/check_guards.py .
python3 -B scripts/check_db_process.py .
python3 -B scripts/check_service.py .
python3 -B scripts/check_extras.py .
```

- **检查通过表示记录中的异常和对照均能被核实。** 检查次数与项目测试通过数分开统计。源码仍是受测版本。`check_core.py` 完成 354 次检查。`check_full.py` 包含核心检查，共 917 次，重读第 7 节 80 次计时的产物，核对摘要并重新计算耗时、峰值中位数及向量误差。`check_wheels.py` 单独核对四个 wheel 环境，394 次检查。对应输出为 `verify.txt`、`verify-wheels.txt`。
- `check_guards.py`、`check_db_process.py`、`check_service.py` 分别复核 B02/B06 的 38 组路径及缓存对照、B01 的 4 组进程对照、B30 的 11 个服务阶段记录。分别完成 359、31、82 次检查，见 `verify-guards.txt`、`verify-db.txt`、`verify-service.txt`。
- `check_extras.py` 复核 B53–B55 的加载器、测试及本机对话结果。随包三轮各 130 次检查，见 `verify-extras.txt`。公开数据只核对当时保存的元数据和摘要，重新逐行比对需联网运行数据源脚本。
- `FINDING_INDEX.csv` 包含 66 个编号和 414 处摘录位置，每个编号一行，给出复跑模式、入口脚本、日志与产物目录。行号按换行符 LF 计，从 1 开始。部分故障直接由 CLI 退出码、安装解析器或独立数据库连接确认。本机 ClickHouse 临时库在实验后释放，SQLite 样本随包保留。
- 根目录是主测，`replay/`、`replay/final/` 为两轮独立复核。将命令末尾的 `.` 换成相应目录可以重验该轮。两轮均有完整的性能产物，四版本 P0 专项另见主测及 `replay/final/`。同名路径、分进程、服务停机和 CI 筛选外的用例为独立补跑，已并入随包的复跑入口。各次运行生成不同目录、端口和库名，含路径的文件按同轮比较。
- `logs/controls.diff`、`logs/index.diff`、`logs/experiments.diff`、`logs/sem.diff` 为实验与原始提交之间的差异。`SHA256SUMS` 用于核对解压后的文件，外部资源摘要另见 `frozen/`。
- 证据包省去虚拟环境、模型权重、ClickHouse 二进制、可重新生成的样图副本、公开数据集正文和 Pickle 序列化文件。保留相关结果、输入清单与日志。`work/` 内包含为演示而故意保留的错误输出，例如截断的 JSONL，不可直接用于训练。

手动核对六组 P0 和模型失败重跑时，可直接打开以下主测文件。每一行的对照文件都在对应目录或同级目录中。

| 编号 | 包内路径 | 检查点 |
|---|---|---|
| B01 | `work/db-process-bozrr6y_/forward-False.json` | 比较 `observed` 中两个库的名称和实际读到的内容，再与 `forward-True.json` 的 `result` 对照。分进程时只有第二库有结果 |
| B02 | `work/guards-g733nxe9/FileStorage-auto-same/p_step1.jsonl` | 此处源文件恰为首步输出。与 `before.jsonl` 对比，原本的大写已变成小写。相邻 `FileStorage-auto-split/` 的 `input.jsonl` 与备份字节相同 |
| B03 | `work/restart-vznmlts1/blankTrue/stream_mem/result.json` | `exit=0`、`final_step=1`，但 `missing=18`，查看同目录的 `prefix.jsonl` 和 `p_step1.jsonl` |
| B04 | `work/reuse-ugc1wurl/FileStorage-change_min/step-3.jsonl` | 对比 `step-2.jsonl`，查看第 68 字节截断的位置 |
| B05 | `work/filecases-mamv53sh/orderStreamBatchedFileStorage1/p_step1.csv` | 表头为 `id,text,amount`，第二条实际数据为 `200,two,2` |
| B06 | `work/guards-g733nxe9/filter-on/p_step1.jsonl` | 两个 `p_step0_batch*.jsonl` 依次只有 ID 1 和 3，最终却包含 1 至 4。对照 `filter-direct/p_step1.jsonl` |
| B30 | `work/service-jtlkfil0/recorded/restored.json` | 服务已恢复，`calls=0` 且两条均为空。对照同级目录中的 `fresh/restored.json` 与 `ledger/restored-report.json`，两种方式均成功补齐两条 |

### 用已安装的 DataFlow 单独复现 B05

以下脚本脱离仓库源码目录运行，只使用临时文件。保存为 `repro_csv.py`，在安装本提交 wheel 的环境中执行 `python repro_csv.py`。运行结束自动清理样本。

```python
import csv
import json
import tempfile
from pathlib import Path

from dataflow.operators.general_text import LowercaseRefiner
from dataflow.pipeline import BatchedPipelineABC
from dataflow.utils.storage import BatchedFileStorage, StreamBatchedFileStorage


class Lower(BatchedPipelineABC):
    def __init__(self, storage):
        super().__init__()
        self.storage = storage
        self.lower = LowercaseRefiner()

    def forward(self):
        self.lower.run(self.storage.step(), input_key="text")


with tempfile.TemporaryDirectory() as tmp:
    source = Path(tmp) / "input.jsonl"
    source.write_text(
        '{"id":1,"text":"ONE","amount":100}\n'
        '{"amount":200,"text":"TWO","id":2}\n'
        '{"id":3,"text":"THREE","amount":300}\n', encoding="utf-8"
    )
    for cls in (StreamBatchedFileStorage, BatchedFileStorage):
        dest = Path(tmp) / cls.__name__
        task = Lower(cls(str(source), str(dest), "p", "csv"))
        task.compile()
        task.forward(batch_size=1)
        state = dest / ".dataflow_checkpoint" / "manifest.json"
        step = json.loads(state.read_text(encoding="utf-8"))["step"]
        with (dest / "p_step1.csv").open(encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        print(cls.__name__, step, len(rows), rows[1])
```

在第 1 节的四个 Python 版本上分别执行了这段代码。忽略常规日志，下面每行依次是存储类、清单步号、输出总行数和第二条数据。业务主键应为 2，金额应为 200。修复后两种读法都应与第二行一致。

```text
StreamBatchedFileStorage 1 3 {'id': '200', 'text': 'two', 'amount': '2'}
BatchedFileStorage 1 3 {'id': '2', 'text': 'two', 'amount': '200'}
```

### 在新环境中重新执行

需要包含该提交的 Git 仓库、Linux x86_64、Bash、Python 3.11 和 venv、Git、curl、tar、`script`、`timeout` 及常见 GNU 工具。首次安装需要联网取得依赖和语料，完整模式还需下载固定版本模型及 ClickHouse。建议预留约 12 GiB 可用内存和 25 GiB 可用磁盘，并避免其他大任务争用。资源估计仅供参考。下列命令先指定仓库路径，再从三种模式中选择一种。后者覆盖前者。

```bash
repo=/path/to/DataFlow
bash replay.sh "$repo" core
bash replay.sh "$repo" full
DF_PUBLIC_GSM8K=1 bash replay.sh "$repo" matrix
```

| 模式 | 运行内容 |
|---|---|
| `core` | 归档与构建 wheel，初始化、CLI、扩展打包、训练格式、文件与批次、显式及自动恢复、SQLite、非默认索引、部分实验对照 |
| `full` | 加上主环境 CPU/API 测试、Ray、ClickHouse、3 个真实本地模型、知识库、向量 SQL、B54–B55 及 80 次计时 |
| `matrix` | 再增加 3.9 安装失败对照、3.10/3.12/3.13 安装与测试、四版本 B01–B06 复核及 B53 数据源兼容性测试。重现所有编号用此模式 |

上面的 `DF_PUBLIC_GSM8K=1` 会匿名访问 Hugging Face 和 ModelScope 的公开数据。保持远程脚本默认禁用。省略这一设置时仍会用三行本地样本执行 B53 的 30 组路径，跳过外部数据集测试。对话用例始终使用本机地址。

脚本用 `git archive` 读取固定提交，在新建的 `/tmp/df-audit-replay-XXXXXXXX` 下建虚拟环境和独立输出，首行打印具体目录。测试中的信号只发送给脚本启动的子进程。ClickHouse、模型和测试 HTTP 服务仅使用本机地址，脚本退出时回收服务。产物保留在本次临时目录，便于检查失败记录。

可选设置 `DF_ASSETS` 为已有资源的绝对路径，目录布局见 `frozen/*.sha256`。本次独立复核复用了下载缓存和已核验的资源，另按固定版本下载权重并比对摘要。首次运行若依赖源、语料或模型资源发生变化，应先检查哈希及安装日志。重跑无法复现时，核查实际导入路径、模型响应与进程退出码。服务生成内容、硬件负载及中断时机均可能导致精确数值不同。

**交付包验收**　北京时间 2026 年 12 月 28 日 23:51 至 29 日 00:35，从上方 SHA-256 对应的压缩包解压，使用已有下载缓存和已核验的资源，在新目录中启用 `DF_PUBLIC_GSM8K=1` 完整执行 `matrix`。复现脚本退出码为 0，解压文件再次通过摘要检查。B53 的原始远程用例仍按记录在 ModelScope 阶段退出 1。此次验收用于确认交付脚本可完整串联，额外计时未并入第 7 节，临时运行目录未装入压缩包。
