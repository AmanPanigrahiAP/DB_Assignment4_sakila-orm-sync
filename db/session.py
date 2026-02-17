from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

SOURCE_DATABASE_URL = "mysql+mysqlconnector://root:PASSWORD@localhost/sakila"
TARGET_DATABASE_URL = "sqlite:///analytics.db"

source_engine = create_engine(SOURCE_DATABASE_URL)
target_engine = create_engine(TARGET_DATABASE_URL)

SourceSession = sessionmaker(bind=source_engine)
TargetSession = sessionmaker(bind=target_engine)