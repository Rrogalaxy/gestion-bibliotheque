from sqlalchemy import create_engine

from classes import borrowings, clients, librarians
from classes.base import Base
from classes.books import author, book, category, genre, publisher

engine = create_engine("sqlite:///library.db")
Base.metadata.create_all(engine)
