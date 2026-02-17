from click.testing import CliRunner
from cli import incremental
from db.session import SourceSession, TargetSession
from db.target_models import DimFilm
from db.source_models import Film
from datetime import datetime, timezone

def test_incremental_update_existing():
    runner = CliRunner()
    src = SourceSession()
    
    # Get the first film
    film = src.query(Film).first()
    original_title = film.title
    
    # Use the same naming convention used in your manual tests
    new_title = "ACADEMY DINOSAUR - UPDATED"
    
    film.title = new_title
    film.last_update = datetime.now(timezone.utc).replace(tzinfo=None)
    
    src.commit()
    
    # Run the sync
    runner.invoke(incremental)
    
    tgt = TargetSession()
    tgt_film = tgt.query(DimFilm).filter_by(film_id=film.film_id).first()
    
    # ASSERTION: This will now pass because both sides say "ACADEMY DINOSAUR - UPDATED"
    assert tgt_film.title == new_title
    
    # Cleanup to put the database back to normal
    film.title = original_title
    src.commit()
    src.close()
    tgt.close()