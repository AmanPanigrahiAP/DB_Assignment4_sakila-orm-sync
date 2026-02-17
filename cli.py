import click
from datetime import datetime, date, timedelta, timezone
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
    Base.metadata.create_all(target_engine)
    session = TargetSession()
    
    if not session.query(DimDate).first():
        start_date = date(2005, 1, 1)
        for i in range(1000):
            d = start_date + timedelta(days=i)
            session.add(DimDate(
                date_key=int(d.strftime('%Y%m%d')),
                date=d, year=d.year, quarter=(d.month-1)//3+1,
                month=d.month, day_of_month=d.day,
                day_of_week=d.weekday(), is_weekend=(d.weekday() >= 5)
            ))
    
    tables = ['dim_film', 'dim_actor', 'dim_customer', 'fact_rental', 'fact_payment']
    for t in tables:
        if not session.query(SyncState).filter_by(table_name=t).first():
            session.add(SyncState(table_name=t, last_sync_timestamp=datetime(2005, 1, 1)))
            
    session.commit()
    click.echo("Init completed successfully.")

@cli.command()
def full_load():
    src = SourceSession()
    tgt = TargetSession()
    
    try:
        tgt.query(FactRental).delete()
        tgt.query(DimCustomer).delete()
        tgt.query(DimFilm).delete()

        for f in src.query(Film).all():
            tgt.add(DimFilm(
                film_id=f.film_id, 
                title=f.title, 
                rating=f.rating, 
                length=f.length, 
                last_update=f.last_update
            ))
        
        customers = src.query(Customer, Address, City, Country).\
            join(Address, Customer.address_id == Address.address_id).\
            join(City, Address.city_id == City.city_id).\
            join(Country, City.country_id == Country.country_id).all()
        
        for cust, addr, city, ctry in customers:
            tgt.add(DimCustomer(
                customer_id=cust.customer_id, 
                first_name=cust.first_name, 
                last_name=cust.last_name, 
                active=cust.active,
                city=city.city, 
                country=ctry.country, 
                last_update=cust.last_update
            ))

        for r in src.query(Rental).all():
            tgt.add(FactRental(
                rental_id=r.rental_id,
                date_key_rented=int(r.rental_date.strftime('%Y%m%d')),
                customer_key=r.customer_id
            ))

        tgt.commit()
        click.echo("Full-load completed successfully.")
    except Exception as e:
        tgt.rollback()
        click.echo(f"Failure: {e}")

@cli.command()
def incremental():
    src = SourceSession()
    tgt = TargetSession()  
    state = tgt.query(SyncState).filter_by(table_name='dim_film').first()
    current_sync_time = datetime.now(timezone.utc).replace(tzinfo=None)   
    updates = src.query(Film).filter(Film.last_update > state.last_sync_timestamp).all()
    
    for f in updates:
        existing = tgt.query(DimFilm).filter_by(film_id=f.film_id).first()
        if existing:
            existing.title = f.title
            existing.rating = f.rating
            existing.length = f.length
            existing.last_update = f.last_update
        else:
            tgt.add(DimFilm(
                film_id=f.film_id, 
                title=f.title, 
                rating=f.rating, 
                length=f.length, 
                last_update=f.last_update
            ))
            
    state.last_sync_timestamp = current_sync_time
    tgt.commit()
    click.echo("Incremental sync completed successfully.")

@cli.command()
@click.option('--days', default=30)
def validate(days):
    src = SourceSession()
    tgt = TargetSession()
    cutoff = datetime.now() - timedelta(days=days)
    
    s_count = src.query(Rental).filter(Rental.rental_date >= cutoff).count()
    t_count = tgt.query(FactRental).join(DimDate, FactRental.date_key_rented == DimDate.date_key)\
                 .filter(DimDate.date >= cutoff.date()).count()
    
    if s_count == t_count:
        click.echo(f"Validation passed for the last {days} days. (Count: {t_count})")
    else:
        click.echo(f"Mismatch! Source: {s_count}, Target: {t_count}")

if __name__ == "__main__":
    cli()