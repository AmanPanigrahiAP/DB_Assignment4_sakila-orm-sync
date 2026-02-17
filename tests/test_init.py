from cli import init
from click.testing import CliRunner
import os

def test_init():
    runner = CliRunner()
    result = runner.invoke(init)
    assert result.exit_code == 0
    assert "Init completed successfully" in result.output
    assert os.path.exists("analytics.db")