# 测试环境与复现 / Test environment and replay

[返回索引 / Index](README.md) · [合并与复跑 / Integration and replay](INTEGRATION.md) · [用例与提交清单 / Case manifest](repro/cases.json)

## 如何读结果 / Reading the results

B01 至 B55 都在 fork 的同一个[基线提交](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042)上复现，再分别在对应的独立提交验证。每份 Issue 附有实际失败的 pytest 用例名，每份 PR 列出基线、修复版本、定向回归及具体检查。定向回归可能额外包含项目已有测试，因此两侧的测试总数可能不同。不同分支间有重叠测试，不能把通过数相加当成独立覆盖量。

All 55 issues were reproduced on the [same fork revision](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) and verified on their respective independent commits. Each issue lists the failed pytest IDs. Each PR records the base, head, targeted results and checks. Fixed runs can include related project tests, so totals can differ between sides. Suites overlap across branches and their pass counts should not be added as unique coverage.

| 范围 / Scope | 中文 | English |
|---|---|---|
| B01–B52 | 将新增测试复制到原始基线，验证预期失败，再运行修复版本和相关测试。 | Copy the new test into a base export, check the expected failures, then run the fixed version with related tests. |
| B53 | 同一份本地语料，两个真实数据集加载器与本地文件对照，普通及延迟存储。修复版本切换依赖环境。 | Reuse one local corpus with two real dataset loaders and a file control across regular and lazy storage. Switch dependency environments for the fix. |
| B54 | 两边各运行自身版本的测试。另核对 `cpu or api` 标记选择。 | Run each revision's tests and separately check marker selection. |
| B55 | 基线临时副本仅替换服务地址。只在本机使用占位密钥，核对一次请求内四条消息的角色和响应。 | Replace only the endpoint in the temporary base example. Use a loopback-only placeholder key and verify roles and response for the four-message request. |

## 复跑 / Replay

使用 Linux x86_64、Git、Bash、GNU tar、curl、Python 3.11 和 uv 0.14.0。完整复跑需要数 GB 依赖与模型文件。请选择可用空间充足的本地目录。首次安装从包索引和公开模型仓库获取文件。脚本只从固定提交导出代码，测试不会切换当前分支。

Use Linux x86_64, Git, Bash, GNU tar, curl, Python 3.11 and uv 0.14.0. A complete replay needs several GB of dependencies and models. Choose a host with enough free local space. Initial setup uses package indexes and public model repositories. Scripts export fixed commits into temporary directories and leave the current checkout on its branch.

### 1. 取得分支并创建环境 / Fetch the branches and create environments

```bash
git clone --branch doc https://github.com/QIW9/DataFlow.git DataFlow-replay
cd DataFlow-replay
git fetch origin 'refs/heads/fix/*:refs/remotes/origin/fix/*'
tools=docs/bugfixes/repro
bash "$tools/setup.sh"
```

执行脚本最后打印的 `source /tmp/dfpy-…/activate` 命令。它启用主环境，同时为 B53 指定第二个 Python。请直接使用打印出的实际路径。`DF_ASSETS` 默认为该临时目录下的 `assets`。已有资源时可先将它设为专用资源目录的绝对路径。

Run the exact `source /tmp/dfpy-…/activate` command printed at the end. It activates the primary environment and sets the B53 interpreter. The default `DF_ASSETS` directory is `assets` within the temporary setup directory. To reuse assets, set it to an absolute, dedicated directory before sourcing the file.

### 2. 单项或完整检查 / One case or the full set

只检查源文件保护可直接执行第一条命令。若需要数据库、模型或语言资源，先运行 `assets.sh`。该脚本按清单校验模型、词表、NLTK 语料和 ClickHouse 软件包。已在缓存中的文件也要通过校验。NLTK 语料请使用普通文件副本，硬链接可能被库拒绝。

For source-file protection alone, run the first command directly. For database, model or language resources, run `assets.sh` first. It verifies model files, tokenizer data, NLTK corpora and the ClickHouse package against recorded digests, including cached files. Use independent copies for NLTK corpora because the library may reject hard links.

```bash
python "$tools/with_services.py" B02
bash "$tools/assets.sh"
python "$tools/with_services.py" B01 B30 B37 B43 B53 B55
python "$tools/with_services.py" all
```

下列命令依次复现 B03 基线、验证 B03 修复、对 B03 追加项目 CI 所用测试选择。`--stage base` 会核对预期的失败项，符合预期则脚本退出码为 0。`--suite` 运行的范围是 `pytest -m 'cpu or api'`。未选中的用例不计入通过项，B55 会在定向验证中独立执行。启用了 `--suite` 的包装脚本会拒绝跳过、收集错误与测试失败。

These commands reproduce B03 on the base, verify only its fix, then add the project's CI selection. With `--stage base` the wrapper returns zero when the expected failure IDs match. The `--suite` option runs `pytest -m 'cpu or api'`. Deselected tests are excluded from the pass count. B55 is exercised separately by its targeted test. The replay wrapper rejects skipped cases, collection errors and unexpected failures.

```bash
python "$tools/with_services.py" B03 --stage base
python "$tools/with_services.py" B03 --stage fixed
python "$tools/with_services.py" B03 --suite
```

多个修复同时应用时，请使用[合并版复跑说明](INTEGRATION.md)和 [combined.py](repro/combined.py)，它们会核对完整文件树。 / For the combined fixes, use the [integration guide](INTEGRATION.md) and [combined.py](repro/combined.py) to check the full Git tree.

### 3. 复用已启动的服务 / Reuse running services

[服务启动器](repro/with_services.py)在临时目录中按需启动测试服务，退出时清理本次启动的进程。它使用[本地推理脚本](repro/models.py)和[回环 ClickHouse 配置](repro/clickhouse.xml)。已有匹配服务时，可以改用 [replay.py](repro/replay.py)，并按下表提供环境变量。请使用专门用于测试的本机实例。ClickHouse 用例会创建和删除随机命名的临时数据库。

The [launcher](repro/with_services.py) starts the needed services in a temporary directory and stops the processes it owns. It uses the [local inference server](repro/models.py) and [loopback ClickHouse configuration](repro/clickhouse.xml). For existing matching services use [replay.py](repro/replay.py) with the variables below. Use dedicated local instances. ClickHouse tests create and drop temporary databases with random names.

| 环境变量 / Variable | 用例 / Cases | 用途 / Purpose |
|---|---|---|
| `DF_CLICKHOUSE_PORT` | B01, B38–B40 | 本机原生 TCP 端口，默认测试用户 / Loopback native TCP port with the default test user |
| `DF_ASSETS` | B26–B29 与服务 / and services | `minilm/`、`qwen/`、`vlm/`、`ch/` 的父目录 / Asset root |
| `DF_QWEN_URL` | B28, B30–B36, B43, B50, B55 | `http://127.0.0.1:PORT`，提供 `/v1/chat/completions`、`/v1/embeddings` 与 GET `/health` |
| `DF_VLM_URL` | B37 | `http://127.0.0.1:PORT/v1`，包括 `/v1` / Include the `/v1` suffix |
| `DF_B53_PYTHON` | B53 | 修复版依赖环境的 Python 绝对路径 / Absolute interpreter path in the fixed dependency environment |
| `NLTK_DATA`, `TIKTOKEN_CACHE_DIR` | 语料和分词 / Corpus and tokenizer | `$DF_ASSETS/nltk_data`, `$DF_ASSETS/tiktoken` |

## 实测配置与范围 / Measured configurations and scope

- **主环境 / Primary**　DataFlow 1.0.13, CPython 3.11.6, torch 2.7.1+cpu, torchvision 0.22.1+cpu, torchaudio 2.7.1+cpu, pandas 2.3.3, NumPy 1.26.4, PyArrow 20.0.0, openpyxl 3.1.5, pytest 9.2.0. [主环境清单 / Primary pins](repro/cpu-py311.txt) · [B53 修复清单 / B53 pins](repro/b53-py311.txt) · [安装脚本 / Setup](repro/setup.sh)
- **存储与并行 / Storage and parallelism**　SQLite 3.42.0, sqlite-vec 0.1.9, ClickHouse 25.8.12.129, clickhouse-driver 0.2.11, Ray 2.61.0, RayOrch 0.1.2. MyScale 适配器使用本机 ClickHouse 原生接口。 / The MyScale adapter was exercised against native local ClickHouse.
- **模型 / Models**　Qwen/Qwen2.5-0.5B-Instruct, sentence-transformers/all-MiniLM-L6-v2, HuggingFaceTB/SmolVLM-256M-Instruct, Transformers 4.57.6. [版本 / Revisions](repro/revisions.txt) · [文件校验 / Checksums](repro/models.sha256) · [资源准备 / Asset setup](repro/assets.sh)
- **判据 / Test oracles**　按用例核对文件字节、行序、字段、响应、请求数、事务锁、来源位置、检查点和安装包内容。B30、B33 还使用可控响应覆盖难以稳定产生的边界值。模型生成文本可能随硬件或版本变化，检查关注调用与数据对应关系。 / Checks include file bytes, row order, fields, responses, call counts, locks, provenance, checkpoints and wheel contents. B30 and B33 supplement actual inference with controlled boundary replies. Generated text can vary across systems. The checks target request handling and data alignment.
- **P0 跨版本验证 / P0 Python matrix**　B01–B06 均在 CPython 3.10.22、3.11.6、3.12.16、3.13.18 上复现基线故障，再分别通过各自分支的定向验证。四个版本中，每个版本按编号依次通过 2、79、77、51、45、8 项，包含重叠的已有测试。55 个独立分支的完整 CPU 与 API 选择使用 3.11.6。[合并版](INTEGRATION.md)另有四个版本的结果。 / On CPython 3.10.22, 3.11.6, 3.12.16 and 3.13.18, B01–B06 each reproduced on the base and passed on its own fix branch. Each interpreter passed 2, 79, 77, 51, 45 and 8 targeted checks respectively, including overlapping existing tests. Each of the 55 independent branches ran the full CPU and API selection on 3.11.6. See the [combined tree](INTEGRATION.md) for the four-version results.
- **限制 / Limits**　没有使用 GPU、Windows、托管 MyScale 或外部商业模型服务。B53 的定向测试使用相同的本机语料。另行运行的[公开数据测试](INTEGRATION.md)在 Hugging Face 上通过逐行对照，在 ModelScope 要求执行第三方脚本时失败。复跑工具不执行远程脚本。B48 的四种 Python 版本安装检查只针对该项与两个示例。 / No GPU, Windows installation, managed MyScale instance or commercial model endpoint was used. The targeted B53 run uses one local corpus. A separate [public dataset test](INTEGRATION.md) matched all rows from Hugging Face and failed when ModelScope required a third-party script. The replay tools leave remote scripts disabled. B48's four-version installation matrix covers that fix and the two examples.
