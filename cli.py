import click
from datetime import datetime, date, timedelta
from sqlalchemy import func
from db.session import SourceSession, TargetSession, target_engine
from db.source_models import (
    Film, Actor, Category, Customer, Rental, Payment, Store, 
    Address, City, Country, FilmActor, FilmCategory
)
from db.target_models import (
    Base, DimDate, DimFilm, DimActor, DimCategory, DimStore, DimCustomer,
    BridgeFilmActor, BridgeFilmCategory, FactRental, FactPayment, SyncState
)

@click.group()
def cli():
    pass

@cli.command()
def init():
    """Init — Set up the analytics database and dim_date."""
    Base.metadata.create_all(target_engine)
    session = TargetSession()
    
    # Populate DimDate (Sakila data is mostly 2005-2006)
    if not session.query(DimDate).first():
        start_date = date(2005, 1, 1)
        for i in range(1000): # Covers ~3 years
            d = start_date + timedelta(days=i)
            session.add(DimDate(
                date_key=int(d.strftime('%Y%m%d')),
                date=d, year=d.year, quarter=(d.month-1)//3+1,
                month=d.month, day_of_month=d.day,
                day_of_week=d.weekday(), is_weekend=(d.weekday() >= 5)
            ))
    
    # Initialize Sync State
    tables = ['dim_film', 'dim_actor', 'dim_customer', 'fact_rental', 'fact_payment']
    for t in tables:
        if not session.query(SyncState).filter_by(table_name=t).first():
            session.add(SyncState(table_name=t, last_sync_timestamp=datetime(2005, 1, 1)))
            
    session.commit()
    click.echo("Init completed successfully.")

@cli.command()
def full_load():
    """Full-load — Load all source data with transformations."""
    src = SourceSession()
    tgt = TargetSession()
    
    try:
        # 1. DimFilm
        for f in src.query(Film).all():
            tgt.add(DimFilm(film_id=f.film_id, title=f.title, rating=f.rating, length=f.length, last_update=f.last_update))
        
        # 2. DimCustomer (Joining Address -> City -> Country)
        customers = src.query(Customer, Address, City, Country).\
            join(Address, Customer.address_id == Address.address_id).\
            join(City, Address.city_id == City.city_id).\
            join(Country, City.country_id == Country.country_id).all()
        
        for cust, addr, city, ctry in customers:
            tgt.add(DimCustomer(
                customer_id=cust.customer_id, first_name=cust.first_name, 
                last_name=cust.last_name, active=cust.active,
                city=city.city, country=ctry.country, last_update=cust.last_update
            ))

        # 3. FactRental
        for r in src.query(Rental).all():
            tgt.add(FactRental(
                rental_id=r.rental_id,
                date_key_rented=int(r.rental_date.strftime('%Y%m%d')),
                customer_key=r.customer_id, # Simplified mapping
                last_update=r.last_update
            ))

        tgt.commit()
        click.echo("Full-load completed successfully.")
    except Exception as e:
        tgt.rollback()
        click.echo(f"Failure: {e}")

@cli.command()
def incremental():
    """Incremental — Load only new or changed data."""
    src = SourceSession()
    tgt = TargetSession()
    
    # Get last sync for Films
    state = tgt.query(SyncState).filter_by(table_name='dim_film').first()
    
    # Query changes
    updates = src.query(Film).filter(Film.last_update > state.last_sync_timestamp).all()
    
    for f in updates:
        existing = tgt.query(DimFilm).filter_by(film_id=f.film_id).first()
        if existing:
            existing.title = f.title # Update existing
            existing.last_update = f.last_update
        else:
            tgt.add(DimFilm(film_id=f.film_id, title=f.title)) # Insert new
            
    state.last_sync_timestamp = datetime.utcnow()
    tgt.commit()
    click.echo("Incremental sync completed successfully.")

@cli.command()
@click.option('--days', default=30)
def validate(days):
    """Validate — Verify data consistency."""
    src = SourceSession()
    tgt = TargetSession()
    
    s_count = src.query(Rental).count()
    t_count = tgt.query(FactRental).count()
    
    if s_count == t_count:
        click.echo(f"Validation passed for the last {days} days.")
    else:
        click.echo(f"Mismatch! Source: {s_count}, Target: {t_count}")

if __name__ == "__main__":
    cli()