from click.testing import CliRunner
from cli import incremental
from db.session import SourceSession, TargetSession
from db.target_models import DimFilm
from db.source_models import Film
from datetime import datetime

def test_incremental_update_existing():
    runner = CliRunner()
    src = SourceSession()
    
    # 1. Change an existing film in MySQL
    film = src.query(Film).first()
    original_title = film.title
    film.title = "UPDATED TITLE"
    film.last_update = datetime.utcnow()
    src.commit()

    # 2. Run incremental
    runner.invoke(incremental)

    # 3. Verify SQLite title has changed
    tgt = TargetSession()
    tgt_film = tgt.query(DimFilm).filter_by(film_id=film.film_id).first()
    assert tgt_film.title == "UPDATED TITLE"

    # Cleanup: revert title
    film.title = original_title
    src.commit()
    src.close()
    tgt.close()