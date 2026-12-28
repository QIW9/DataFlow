import subprocess
import sys

import pytest

pytestmark = pytest.mark.cpu


@pytest.mark.parametrize("sub", ["base", "all", "reasoning", "typo"])
def test_cli_initializes_advertised_templates(tmp_path, sub):
    proc = subprocess.run(
        [sys.executable, "-m", "dataflow.cli", "init", "--sub", sub],
        cwd=tmp_path, capture_output=True, text=True, timeout=90,
    )
    if sub == "typo":
        assert proc.returncode != 0
        assert not list(tmp_path.iterdir())
        return
    assert proc.returncode == 0, proc.stderr
    assert (tmp_path / "cpu_pipelines/reasoning_pipeline.py").is_file()
    assert (tmp_path / "api_pipelines/reasoning_math_pipeline.py").is_file()
    assert (tmp_path / "example_data/ReasoningPipeline/pipeline_math_short.json").is_file()
    assert (tmp_path / "cpu_pipelines/text2sql_pipeline.py").is_file() == (sub != "reasoning")
