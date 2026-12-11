# Title : books
# Author : theolaederach (Théo Läderach),KayrosSteelhand (Louan Baconnier)
# Last edit :
# Description : Get all the books, delete, or add

from typing import TypedDict

from sqlalchemy.orm import Session
from sqlalchemy.sql import select

from classes.books import book
from classes.books.author import Author
from classes.books.category import Category
from classes.books.publisher import Publisher
from classes.database import engine


class BookRecord(TypedDict):
    id: int
    title: str
    author: str
    publisher: str
    kind: str
    condition: int


def getAllBooks(categorie=0, publisher=0, author=0, hp=0) -> list[BookRecord]:
    filters = []

    if categorie != 0:
        filters.append(book.Book.category_id == categorie)

    if publisher != 0:
        filters.append(book.Book.publisher_id == publisher)

    if author != 0:
        filters.append(book.Book.author_id == author)

    if hp != 0:
        filters.append(book.Book.healthpoint == hp)

    stmt = (
        select(
            book.Book.id,
            book.Book.title,
            Author.name.label("author"),
            Publisher.name.label("publisher"),
            Category.name.label("kind"),
            book.Book.healthpoint.label("condition"),
        )
        .join(book.Book.author)
        .join(book.Book.publisher)
        .join(book.Book.category)
        .where(*filters)
        .order_by(book.Book.title)
    )
    with Session(engine) as session:
        return [BookRecord(**row._mapping) for row in session.execute(stmt)]


def addBoocks(
    title: str,
    author: str,
    edition: str,
):
    pass
