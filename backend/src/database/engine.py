from sqlmodel import Field, Session, SQLModel, create_engine, select
from dotenv import load_dotenv
import os
load_dotenv()


# A SQLModel engine (underneath it's actually a SQLAlchemy engine) is what holds the connections to the database.

# You would have one single engine object for all your code to connect to the same database.


postgres_url = os.getenv("DATABASEURL")

engine = create_engine(postgres_url, echo=True)

def create_db_table():
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session

