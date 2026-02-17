from click.testing import CliRunner
from cli import incremental
from db.session import SourceSession, TargetSession
from db.source_models import Film
from db.target_models import DimFilm
from datetime import datetime, timezone

def test_incremental_new_record():
    runner = CliRunner()
    src = SourceSession()
    tgt = TargetSession()  
    new_film = Film(
        title="TEST INCREMENTAL FILM", 
        language_id=1, 
        last_update=datetime.now(timezone.utc).replace(tzinfo=None)
    )   
    src.add(new_film)
    src.commit()  
    result = runner.invoke(incremental)
    assert result.exit_code == 0  
    tgt_film = tgt.query(DimFilm).filter_by(title="TEST INCREMENTAL FILM").first()
    assert tgt_film is not None
    src.delete(new_film)
    src.commit()
    src.close()
    tgt.close()