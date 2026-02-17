from click.testing import CliRunner
from cli import validate
from db.session import SourceSession, TargetSession
from db.source_models import Rental
from db.target_models import FactRental

def test_validate_consistency():
    runner = CliRunner()
    src = SourceSession()
    tgt = TargetSession()

    # Get counts from both
    src_count = src.query(Rental).count()
    tgt_count = tgt.query(FactRental).count()

    result = runner.invoke(validate, ['--days', '30'])
    
    if src_count == tgt_count:
        assert "Validation passed" in result.output
    else:
        assert "Mismatch" in result.output
    
    src.close()
    tgt.close()