from email import message_from_bytes
from pathlib import Path
import shutil
import subprocess
from zipfile import ZipFile

from packaging.specifiers import SpecifierSet
import pytest

pytestmark = pytest.mark.cpu


def test_wheel_python_floor(tmp_path):
    uv = shutil.which("uv")
    if not uv:
        pytest.skip("uv is required to build the wheel")
    root = Path(__file__).resolve().parents[2]
    project = tmp_path / "project"
    shutil.copytree(root / "dataflow", project / "dataflow")
    for name in ["LICENSE", "pyproject.toml", "MANIFEST.in", "README.md", "requirements.txt"]:
        shutil.copy2(root / name, project / name)
    subprocess.run([uv, "build", "--wheel", "--out-dir", tmp_path], cwd=project, check=True)
    wheel, = tmp_path.glob("*.whl")
    with ZipFile(wheel) as archive:
        metadata, = [entry for entry in archive.namelist() if entry.endswith(".dist-info/METADATA")]
        versions = SpecifierSet(message_from_bytes(archive.read(metadata))["Requires-Python"])
    assert "3.9.25" not in versions
    assert "3.10.0" in versions
    assert "3.12.0" in versions
    assert "4.0.0" not in versions
