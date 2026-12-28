"""Replay a baseline and its independent fix from a clone with the branch objects."""

import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
MANIFEST = json.loads((HERE / "cases.json").read_text(encoding="utf-8"))
CPU_TEST = ["-B", "-m", "pytest", "-q", "-ra", "--tb=short", "-p", "no:cacheprovider"]
CLICKHOUSE = {"B01", "B38", "B39", "B40"}
TEXT = {"B28", "B30", "B31", "B32", "B33", "B34", "B35", "B36", "B43", "B50", "B55"}
TOKENIZER = {"B26", "B27", "B28", "B29"}


def loopback(name):
    value = os.environ.get(name, "").rstrip("/")
    parsed = urlsplit(value)
    if (parsed.scheme != "http" or parsed.hostname not in {"localhost", "127.0.0.1"}
            or not parsed.port or parsed.username or parsed.password or parsed.query or parsed.fragment
            or parsed.path != ("/v1" if name == "DF_VLM_URL" else "")):
        raise ValueError(f"{name} must point to the documented loopback service")
    return value


def environment(case, scratch):
    env = os.environ.copy()
    for name in ("DF_API_KEY", "API_KEY", "OPENAI_API_KEY", "HF_TOKEN", "RAY_ADDRESS",
                 "DF_API_URL", "DF_MODEL_NAME", "PYTEST_ADDOPTS"):
        env.pop(name, None)
    env.update(
        PYTHONHASHSEED="0", PYTHONDONTWRITEBYTECODE="1", TOKENIZERS_PARALLELISM="false",
        OMP_NUM_THREADS="2", OPENBLAS_NUM_THREADS="1", RAY_USAGE_STATS_ENABLED="0",
        HF_HUB_OFFLINE="1", HF_DATASETS_OFFLINE="1", GRADIO_ANALYTICS_ENABLED="False",
        NO_PROXY="localhost,127.0.0.1", no_proxy="localhost,127.0.0.1", TMPDIR=str(scratch),
    )
    if case in CLICKHOUSE and not env.get("DF_CLICKHOUSE_PORT"):
        raise ValueError("Set DF_CLICKHOUSE_PORT for a disposable local server")
    if case in TOKENIZER and not (Path(env.get("DF_ASSETS", "")) / "minilm").is_dir():
        raise ValueError("Set DF_ASSETS to the directory containing minilm")
    if case in TEXT:
        url = loopback("DF_QWEN_URL")
        if case == "B55":
            env.update(DF_API_URL=url + "/v1/chat/completions", DF_API_KEY="local-test-only")
    if case == "B37":
        loopback("DF_VLM_URL")
    return env


def export_revision(repo, revision, dest):
    dest.mkdir()
    with tempfile.TemporaryFile() as archive:
        subprocess.run(
            ["git", "-C", repo, "archive", "--format=tar", revision],
            check=True, stdout=archive,
        )
        archive.seek(0)
        subprocess.run(["tar", "-xf", "-", "-C", dest], check=True, stdin=archive)


def run_pytest(case, stage, root, args, env, executable, case_info):
    local = dict(env, PYTHONPATH=str(root), DF_SOURCE=str(root))
    local["PATH"] = str(Path(executable).parent) + os.pathsep + env["PATH"]
    command = [executable, *CPU_TEST, *args]
    print(f"\n{case} {stage}  {' '.join(command)}", flush=True)
    proc = subprocess.run(
        command, cwd=root, env=local, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        timeout=1200, text=True, errors="replace",
    )
    print(proc.stdout, flush=True)
    summary = next((line for line in reversed(proc.stdout.splitlines())
                    if re.search(r"\d+ (passed|failed|error|skipped).* in [\d.]+s", line)), "")
    if not summary or re.search(r"\b(skipped|errors?|xfailed|xpassed)\b", summary):
        raise RuntimeError(f"{case} {stage} had an incomplete run")
    if stage == "base":
        failures = [line[7:].split(" - ")[0] for line in proc.stdout.splitlines()
                    if line.startswith("FAILED ")]
        if proc.returncode != 1 or sorted(failures) != sorted(case_info["base_failures"]):
            raise RuntimeError(f"{case} did not reproduce the expected failing test IDs")
        if case == "B55" and "环境变量 API_KEY" not in proc.stdout:
            raise RuntimeError("B55 did not reach the original environment check")
        expected = case_info["base_passed"]
    else:
        if proc.returncode != 0:
            raise RuntimeError(f"{case} {stage} failed")
        if stage == "suite":
            return
        expected = case_info["fixed_passed"]
    count = re.search(r"(\d+) passed", summary)
    if (int(count[1]) if count else 0) != expected:
        raise RuntimeError(f"{case} {stage} changed the expected pass count")


def replay(case, args):
    info = MANIFEST["cases"][case]
    fixed_python = sys.executable
    if case == "B53":
        fixed_python = os.environ.get("DF_B53_PYTHON", "")
        if not Path(fixed_python).is_file():
            raise ValueError("Set DF_B53_PYTHON to the interpreter with the B53 dependency set")
        fixed_python = os.path.abspath(fixed_python)
    # Keep the root short for Ray's POSIX socket filenames.
    with tempfile.TemporaryDirectory(prefix="df-", dir="/tmp") as temp:
        scratch = Path(temp)
        base, fixed = scratch / "base", scratch / "fixed"
        env = environment(case, scratch)
        export_revision(args.repo, info["commit"], fixed)
        if args.stage in {"both", "base"}:
            export_revision(args.repo, MANIFEST["base"], base)
            path = info["test"]
            if case not in {"B54", "B55"}:
                shutil.copyfile(fixed / path, base / path)
            elif case == "B55":
                # Never use the address embedded in the original example.
                target = base / path
                source, changes = re.subn(
                    r'http://[0-9.]+:[0-9]+/v1/chat/completions', env["DF_API_URL"],
                    target.read_text(encoding="utf-8"),
                )
                if changes != 1:
                    raise RuntimeError("Could not route the baseline conversation to loopback")
                target.write_text(source, encoding="utf-8")
            run_pytest(case, "base", base, info["base_args"], env, sys.executable, info)
        if args.stage in {"both", "fixed"}:
            run_pytest(case, "fixed", fixed, info["fixed_args"], env, fixed_python, info)
        if args.suite:
            # B55's placeholder and URL belong only to its explicit conversation.
            suite_env = env.copy()
            for key in ("DF_API_KEY", "DF_API_URL", "DF_MODEL_NAME"):
                suite_env.pop(key, None)
            run_pytest(case, "suite", fixed, ["-m", "cpu or api"], suite_env, fixed_python, info)
    print(f"OK {case} {args.stage}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ids", nargs="+", help="B01 through B55, or all")
    parser.add_argument("--repo", type=Path, default=HERE.parents[2], help="Path to the Git clone")
    parser.add_argument("--stage", choices=["base", "fixed", "both"], default="both")
    parser.add_argument("--suite", action="store_true", help="Also run the CPU/API selection on the fix")
    options = parser.parse_args()
    names = list(MANIFEST["cases"]) if options.ids == ["all"] else options.ids
    for name in names:
        if name not in MANIFEST["cases"]:
            parser.error(f"Unknown case {name}")
        replay(name, options)
