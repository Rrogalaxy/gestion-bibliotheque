# Title : Borrowings
# Author : theolaederach (Théo Läderach),KayrosSteelhand (Louan Baconnier)
# Last edit :
# Description : Borrowing class.

from sqlalchemy import Column, ForeignKey, Table
from sqlalchemy.types import Date

from classes.base import Base

borrowings: Table = Table(
    "borrowings",
    Base.metadata,
    Column("book_id", ForeignKey("books.id"), primary_key=True),
    Column("client_id", ForeignKey("clients.id"), primary_key=True),
    Column("borrowed_at", Date),
    Column("return_date", Date),
)
