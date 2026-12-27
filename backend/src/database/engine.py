from sqlmodel import Field, Session, SQLModel, create_engine, select
from dotenv import load_dotenv
import os
load_dotenv()


# A SQLModel engine (underneath it's actually a SQLAlchemy engine) is what holds the connections to the database.

# You would have one single engine object for all your code to connect to the same database.


postgres_url = os.getenv("DATABASEURL")

if postgres_url and postgres_url.startswith("postgres://"):
    postgres_url = "postgresql://" + postgres_url.removeprefix("postgres://")

if postgres_url and postgres_url.startswith("postgresql://"):
    postgres_url = postgres_url.replace("postgresql://", "postgresql+psycopg2://", 1)

if not postgres_url:
    raise RuntimeError("DATABASEURL is not set. Configure it before starting the application.")

engine = create_engine(postgres_url, echo=True)

def create_db_table():
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session

