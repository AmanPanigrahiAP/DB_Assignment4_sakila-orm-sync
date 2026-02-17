from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Float
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()

class Language(Base):
    __tablename__ = 'language'
    language_id = Column(Integer, primary_key=True)
    name = Column(String)

class Country(Base):
    __tablename__ = 'country'
    country_id = Column(Integer, primary_key=True)
    country = Column(String)

class City(Base):
    __tablename__ = 'city'
    city_id = Column(Integer, primary_key=True)
    city = Column(String)
    country_id = Column(Integer, ForeignKey('country.country_id'))

class Address(Base):
    __tablename__ = 'address'
    address_id = Column(Integer, primary_key=True)
    address = Column(String)
    city_id = Column(Integer, ForeignKey('city.city_id'))

class Actor(Base):
    __tablename__ = 'actor'
    actor_id = Column(Integer, primary_key=True)
    first_name = Column(String)
    last_name = Column(String)
    last_update = Column(DateTime)

class Category(Base):
    __tablename__ = 'category'
    category_id = Column(Integer, primary_key=True)
    name = Column(String)

class Film(Base):
    __tablename__ = 'film'
    film_id = Column(Integer, primary_key=True)
    title = Column(String)
    release_year = Column(Integer)
    language_id = Column(Integer, ForeignKey('language.language_id'))
    length = Column(Integer)
    rating = Column(String)
    last_update = Column(DateTime)

class FilmActor(Base):
    __tablename__ = 'film_actor'
    actor_id = Column(Integer, ForeignKey('actor.actor_id'), primary_key=True)
    film_id = Column(Integer, ForeignKey('film.film_id'), primary_key=True)

class FilmCategory(Base):
    __tablename__ = 'film_category'
    film_id = Column(Integer, ForeignKey('film.film_id'), primary_key=True)
    category_id = Column(Integer, ForeignKey('category.category_id'), primary_key=True)

class Store(Base):
    __tablename__ = 'store'
    store_id = Column(Integer, primary_key=True)
    address_id = Column(Integer, ForeignKey('address.address_id'))
    last_update = Column(DateTime)

class Customer(Base):
    __tablename__ = 'customer'
    customer_id = Column(Integer, primary_key=True)
    first_name = Column(String)
    last_name = Column(String)
    active = Column(Integer)
    address_id = Column(Integer, ForeignKey('address.address_id'))
    store_id = Column(Integer, ForeignKey('store.store_id'))
    last_update = Column(DateTime)

class Rental(Base):
    __tablename__ = 'rental'
    rental_id = Column(Integer, primary_key=True)
    rental_date = Column(DateTime)
    inventory_id = Column(Integer)
    customer_id = Column(Integer, ForeignKey('customer.customer_id'))
    return_date = Column(DateTime)
    staff_id = Column(Integer)
    last_update = Column(DateTime)

class Payment(Base):
    __tablename__ = 'payment'
    payment_id = Column(Integer, primary_key=True)
    customer_id = Column(Integer, ForeignKey('customer.customer_id'))
    staff_id = Column(Integer)
    rental_id = Column(Integer, ForeignKey('rental.rental_id'))
    amount = Column(Float)
    payment_date = Column(DateTime)