import os
from pathlib import Path
import shutil
import subprocess
import sys
from zipfile import ZipFile

import pytest

from dataflow.cli_funcs.cli_init import init_repo_scaffold

pytestmark = pytest.mark.cpu


def test_generated_extension_registers_from_wheel(tmp_path, monkeypatch):
    uv = shutil.which("uv")
    if not uv:
        pytest.skip("uv is needed to build the generated wheel")
    monkeypatch.chdir(tmp_path)
    init_repo_scaffold(no_input=True)
    repo = tmp_path / "my-dataflow-extension"
    subprocess.run([uv, "build", "--wheel", "--out-dir", tmp_path], cwd=repo, check=True)
    wheel, = tmp_path.glob("*.whl")
    installed = tmp_path / "installed"
    subprocess.run([uv, "pip", "install", "--no-deps", "--target", installed, wheel], check=True)
    # Import from the wheel outside the scaffold directory.
    env = os.environ.copy()
    env["PYTHONPATH"] = os.pathsep.join([str(installed), str(Path(__file__).resolve().parents[2])])
    subprocess.run([sys.executable, repo / "test/test_registed_op.py"], cwd=tmp_path, env=env, check=True)
    with ZipFile(wheel) as package:
        for folder in ["operators", "prompts", "pipelines"]:
            assert any(f"/{folder}/" in path and path.endswith(".py") for path in package.namelist())
