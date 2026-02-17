from click.testing import CliRunner
from cli import incremental
from db.session import SourceSession, TargetSession
from db.source_models import Film
from db.target_models import DimFilm
from datetime import datetime

def test_incremental_new_record():
    runner = CliRunner()
    src = SourceSession()
    tgt = TargetSession()

    # 1. Add a dummy film to MySQL
    new_film = Film(
        title="TEST INCREMENTAL FILM", 
        language_id=1, 
        last_update=datetime.utcnow()
    )
    src.add(new_film)
    src.commit()

    # 2. Run incremental command
    result = runner.invoke(incremental)
    assert result.exit_code == 0

    # 3. Verify it exists in SQLite
    tgt_film = tgt.query(DimFilm).filter_by(title="TEST INCREMENTAL FILM").first()
    assert tgt_film is not None
    
    # Cleanup
    src.delete(new_film)
    src.commit()
    src.close()
    tgt.close()