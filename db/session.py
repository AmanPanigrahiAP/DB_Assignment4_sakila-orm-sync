from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Use empty password for root as discussed
SOURCE_DATABASE_URL = "mysql+mysqlconnector://root:@localhost:3306/sakila"
TARGET_DATABASE_URL = "sqlite:///analytics.db"

source_engine = create_engine(SOURCE_DATABASE_URL)
target_engine = create_engine(TARGET_DATABASE_URL)

SourceSession = sessionmaker(bind=source_engine)
TargetSession = sessionmaker(bind=target_engine)