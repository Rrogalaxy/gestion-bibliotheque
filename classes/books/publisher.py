# Title : Publisher
# Author : theolaederach (Théo Läderach),KayrosSteelhand (Louan Baconnier)
# Last edit :
# Description : Publisher class.Definewhich publishing house a book is published by.

from typing import TYPE_CHECKING

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from classes.base import Base

if TYPE_CHECKING:
    # only evaluated by the type checker, never at runtime
    from classes.books.book import Book


class Publisher(Base):
    __tablename__ = "publishers"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(255))

    books: Mapped[list["Book"]] = relationship(back_populates="publisher")
