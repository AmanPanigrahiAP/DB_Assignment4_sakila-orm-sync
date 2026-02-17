from click.testing import CliRunner
from cli import incremental
from db.session import SourceSession, TargetSession
from db.target_models import DimFilm
from db.source_models import Film
from datetime import datetime, timezone

def test_incremental_update_existing():
    runner = CliRunner()
    src = SourceSession()
    film = src.query(Film).first()
    original_title = film.title
    new_title = "ACADEMY DINOSAUR - UPDATED" 
    film.title = new_title
    film.last_update = datetime.now(timezone.utc).replace(tzinfo=None) 
    src.commit()
    runner.invoke(incremental)
    tgt = TargetSession()
    tgt_film = tgt.query(DimFilm).filter_by(film_id=film.film_id).first()
    assert tgt_film.title == new_title
    film.title = original_title
    src.commit()
    src.close()
    tgt.close()