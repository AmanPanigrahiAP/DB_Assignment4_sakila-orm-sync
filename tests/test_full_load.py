from cli import full_load
from click.testing import CliRunner
from db.session import TargetSession
from db.target_models import DimFilm

def test_full_load_data_exists():
    runner = CliRunner()
    runner.invoke(full_load)
    session = TargetSession()
    count = session.query(DimFilm).count()
    assert count > 0
    session.close()