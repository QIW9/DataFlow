"""Start only the local services required for a replay, then stop them on exit."""

from contextlib import ExitStack, contextmanager
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time
from urllib.request import urlopen

from replay import CLICKHOUSE, HERE, MANIFEST, TEXT


@contextmanager
def child(command, directory, log_path):
    with log_path.open("w") as log:
        process = subprocess.Popen(command, cwd=directory, stdout=log, stderr=subprocess.STDOUT)
        try:
            yield process
        finally:
            process.terminate()
            try:
                process.wait(timeout=20)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()


def ready(process, probe, log_path):
    deadline = time.monotonic() + 240
    while process.poll() is None and time.monotonic() < deadline:
        try:
            value = probe()
            if value:
                return value
        except OSError:
            pass
        time.sleep(0.25)
    print(log_path.read_text(errors="replace")[-3000:], file=sys.stderr)
    raise RuntimeError(f"{log_path.stem} failed to start")


def clickhouse(stack, assets, folder):
    binary = assets / "ch/clickhouse"
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = str(sock.getsockname()[1])
    config = (HERE / "clickhouse.xml").read_text()
    (folder / "config.xml").write_text(config.replace(">19372<", f">{port}<"))
    log = folder / "clickhouse.log"
    process = stack.enter_context(child(
        [binary, "server", "--config-file=config.xml", "--pid-file=server.pid"], folder, log,
    ))

    def probe():
        if not (folder / "server.pid").exists():
            return False
        result = subprocess.run(
            [binary, "client", "--host=127.0.0.1", "--port", port, "--query=SELECT version()"],
            capture_output=True, text=True, timeout=10,
        )
        return port if result.returncode == 0 and result.stdout.strip() else False

    return ready(process, probe, log)


def model(stack, mode, folder):
    log, marker = folder / (mode + ".log"), folder / (mode + ".url")
    process = stack.enter_context(child(
        [sys.executable, HERE / "models.py", mode, marker], folder, log,
    ))

    def probe():
        root = marker.read_text()
        with urlopen(root + "/health", timeout=2) as response:
            if response.status == 200:
                return root
        return False

    return ready(process, probe, log)


def main(args):
    if not args:
        raise SystemExit("Provide case IDs (B01 B02 etc.) or all. Options follow the case IDs.")
    ids = set(MANIFEST["cases"]) if "all" in args else set(args).intersection(MANIFEST["cases"])
    assets = Path(os.environ["DF_ASSETS"]).resolve()
    os.environ.update(
        DF_ASSETS=str(assets), NO_PROXY="127.0.0.1,localhost", no_proxy="127.0.0.1,localhost",
        HF_HUB_OFFLINE="1", TOKENIZERS_PARALLELISM="false",
        NLTK_DATA=str(assets / "nltk_data"), TIKTOKEN_CACHE_DIR=str(assets / "tiktoken"),
    )
    with tempfile.TemporaryDirectory(prefix="dfsvc-", dir="/tmp") as d, ExitStack() as stack:
        folder = Path(d)
        if ids & CLICKHOUSE:
            os.environ["DF_CLICKHOUSE_PORT"] = clickhouse(stack, assets, folder)
        if ids & TEXT:
            os.environ["DF_QWEN_URL"] = model(stack, "text", folder)
        if "B37" in ids:
            os.environ["DF_VLM_URL"] = model(stack, "vision", folder) + "/v1"
        subprocess.run([sys.executable, HERE / "replay.py", *args], check=True)


if __name__ == "__main__":
    main(sys.argv[1:])
