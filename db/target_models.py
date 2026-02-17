from sqlalchemy import Column, Integer, String, Float, Date, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import declarative_base

Base = declarative_base()

# --- DIMENSIONS ---

class DimDate(Base):
    __tablename__ = 'dim_date'
    date_key = Column(Integer, primary_key=True)  # Format: YYYYMMDD
    date = Column(Date)
    year = Column(Integer)
    quarter = Column(Integer)
    month = Column(Integer)
    day_of_month = Column(Integer)
    day_of_week = Column(Integer)
    is_weekend = Column(Boolean)

class DimFilm(Base):
    __tablename__ = 'dim_film'
    film_key = Column(Integer, primary_key=True, autoincrement=True) # Surrogate Key
    film_id = Column(Integer)  # Natural Key
    title = Column(String)
    rating = Column(String)
    length = Column(Integer)
    language = Column(String)
    release_year = Column(Integer)
    last_update = Column(DateTime)

class DimActor(Base):
    __tablename__ = 'dim_actor'
    actor_key = Column(Integer, primary_key=True, autoincrement=True)
    actor_id = Column(Integer)
    first_name = Column(String)
    last_name = Column(String)
    last_update = Column(DateTime)

class DimCategory(Base):
    __tablename__ = 'dim_category'
    category_key = Column(Integer, primary_key=True, autoincrement=True)
    category_id = Column(Integer)
    name = Column(String)
    last_update = Column(DateTime)

class DimStore(Base):
    __tablename__ = 'dim_store'
    store_key = Column(Integer, primary_key=True, autoincrement=True)
    store_id = Column(Integer)
    city = Column(String)
    country = Column(String)
    last_update = Column(DateTime)

class DimCustomer(Base):
    __tablename__ = 'dim_customer'
    customer_key = Column(Integer, primary_key=True, autoincrement=True)
    customer_id = Column(Integer)
    first_name = Column(String)
    last_name = Column(String)
    active = Column(Integer)
    city = Column(String)
    country = Column(String)
    last_update = Column(DateTime)

# --- BRIDGES (Many-to-Many) ---

class BridgeFilmActor(Base):
    __tablename__ = 'bridge_film_actor'
    film_key = Column(Integer, ForeignKey('dim_film.film_key'), primary_key=True)
    actor_key = Column(Integer, ForeignKey('dim_actor.actor_key'), primary_key=True)

class BridgeFilmCategory(Base):
    __tablename__ = 'bridge_film_category'
    film_key = Column(Integer, ForeignKey('dim_film.film_key'), primary_key=True)
    category_key = Column(Integer, ForeignKey('dim_category.category_key'), primary_key=True)

# --- FACTS ---

class FactRental(Base):
    __tablename__ = 'fact_rental'
    fact_rental_key = Column(Integer, primary_key=True, autoincrement=True)
    rental_id = Column(Integer)
    date_key_rented = Column(Integer, ForeignKey('dim_date.date_key'))
    date_key_returned = Column(Integer, ForeignKey('dim_date.date_key'))
    film_key = Column(Integer, ForeignKey('dim_film.film_key'))
    store_key = Column(Integer, ForeignKey('dim_store.store_key'))
    customer_key = Column(Integer, ForeignKey('dim_customer.customer_key'))
    staff_id = Column(Integer)
    rental_duration_days = Column(Integer)

class FactPayment(Base):
    __tablename__ = 'fact_payment'
    fact_payment_key = Column(Integer, primary_key=True, autoincrement=True)
    payment_id = Column(Integer)
    date_key_paid = Column(Integer, ForeignKey('dim_date.date_key'))
    customer_key = Column(Integer, ForeignKey('dim_customer.customer_key'))
    store_key = Column(Integer, ForeignKey('dim_store.store_key'))
    staff_id = Column(Integer)
    amount = Column(Float)

# --- UTILITY ---

class SyncState(Base):
    __tablename__ = 'sync_state'
    table_name = Column(String, primary_key=True)
    last_sync_timestamp = Column(DateTime)