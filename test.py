"""Seed the SQLite database with sample book data for development."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from classes.books.author import Author
from classes.books.book import Book
from classes.books.category import Category
from classes.books.genre import Genre
from classes.books.publisher import Publisher
from classes.database import engine

BOOKS = (
    {
        "title": "Les Misérables",
        "isbn": "TEST-ISBN-0001",
        "description": "Un ancien forçat tente de reconstruire sa vie dans la France du XIXe siècle.",
        "age_limit": 12,
        "author": "Victor Hugo",
        "publisher": "Éditions du Phare",
        "category": "Roman",
        "genres": ("Classique", "Historique"),
    },
    {
        "title": "Notre-Dame de Paris",
        "isbn": "TEST-ISBN-0002",
        "description": "Une histoire de passions et de destins dans le Paris médiéval.",
        "age_limit": 12,
        "author": "Victor Hugo",
        "publisher": "Éditions du Phare",
        "category": "Roman",
        "genres": ("Classique", "Historique"),
    },
    {
        "title": "Le Comte de Monte-Cristo",
        "isbn": "TEST-ISBN-0003",
        "description": "Edmond Dantès prépare sa revanche après une longue incarcération.",
        "age_limit": 12,
        "author": "Alexandre Dumas",
        "publisher": "La Plume d'Or",
        "category": "Roman",
        "genres": ("Aventure", "Historique"),
    },
    {
        "title": "Vingt mille lieues sous les mers",
        "isbn": "TEST-ISBN-0004",
        "description": "Le capitaine Nemo parcourt les océans à bord du sous-marin Nautilus.",
        "age_limit": 10,
        "author": "Jules Verne",
        "publisher": "Éditions du Phare",
        "category": "Roman",
        "genres": ("Aventure", "Science-fiction"),
    },
    {
        "title": "Le Tour du monde en quatre-vingts jours",
        "isbn": "TEST-ISBN-0005",
        "description": "Phileas Fogg relève le défi de faire le tour du monde en quatre-vingts jours.",
        "age_limit": 10,
        "author": "Jules Verne",
        "publisher": "La Plume d'Or",
        "category": "Roman",
        "genres": ("Aventure", "Classique"),
    },
    {
        "title": "L'Île mystérieuse",
        "isbn": "TEST-ISBN-0006",
        "description": "Des naufragés organisent leur survie sur une île inconnue.",
        "age_limit": 10,
        "author": "Jules Verne",
        "publisher": "Éditions du Phare",
        "category": "Roman",
        "genres": ("Aventure", "Science-fiction"),
    },
    {
        "title": "Candide",
        "isbn": "TEST-ISBN-0007",
        "description": "Un jeune homme découvre le monde au fil d'un voyage satirique.",
        "age_limit": 14,
        "author": "Voltaire",
        "publisher": "Le Livre Ouvert",
        "category": "Conte",
        "genres": ("Classique", "Satire"),
    },
    {
        "title": "Germinal",
        "isbn": "TEST-ISBN-0008",
        "description": "Des mineurs du nord de la France se soulèvent contre leurs conditions de travail.",
        "age_limit": 14,
        "author": "Émile Zola",
        "publisher": "Le Livre Ouvert",
        "category": "Roman",
        "genres": ("Classique", "Social"),
    },
    {
        "title": "Le Rouge et le Noir",
        "isbn": "TEST-ISBN-0009",
        "description": "Julien Sorel cherche à s'élever dans la société française du XIXe siècle.",
        "age_limit": 14,
        "author": "Stendhal",
        "publisher": "La Plume d'Or",
        "category": "Roman",
        "genres": ("Classique", "Historique"),
    },
    {
        "title": "L'Avare",
        "isbn": "TEST-ISBN-0010",
        "description": "Une comédie où l'avarice d'Harpagon bouleverse la vie de sa famille.",
        "age_limit": 10,
        "author": "Molière",
        "publisher": "Le Livre Ouvert",
        "category": "Théâtre",
        "genres": ("Classique", "Comédie"),
    },
    {
        "title": "Frankenstein",
        "isbn": "TEST-ISBN-0011",
        "description": "Un savant donne vie à une créature et doit faire face aux conséquences de son expérience.",
        "age_limit": 14,
        "author": "Mary Shelley",
        "publisher": "Les Pages Bleues",
        "category": "Roman",
        "genres": ("Classique", "Science-fiction"),
    },
    {
        "title": "Dracula",
        "isbn": "TEST-ISBN-0012",
        "description": "Un groupe de personnages affronte un mystérieux comte venu de Transylvanie.",
        "age_limit": 14,
        "author": "Bram Stoker",
        "publisher": "Les Pages Bleues",
        "category": "Roman",
        "genres": ("Classique", "Fantastique"),
    },
    {
        "title": "Le Signe des quatre",
        "isbn": "TEST-ISBN-0013",
        "description": "Sherlock Holmes enquête sur un trésor disparu et un meurtre mystérieux.",
        "age_limit": 12,
        "author": "Arthur Conan Doyle",
        "publisher": "Les Pages Bleues",
        "category": "Roman",
        "genres": ("Classique", "Enquête"),
    },
    {
        "title": "Le Magicien d'Oz",
        "isbn": "TEST-ISBN-0014",
        "description": "Dorothy et ses compagnons suivent la route de briques jaunes vers la cité d'Émeraude.",
        "age_limit": 8,
        "author": "L. Frank Baum",
        "publisher": "Le Livre Ouvert",
        "category": "Conte",
        "genres": ("Aventure", "Fantastique"),
    },
)


def seed_database() -> None:
    """Insert the sample books and their related records once."""
    with Session(engine) as session, session.begin():
        authors: dict[str, Author] = {}
        publishers: dict[str, Publisher] = {}
        categories: dict[str, Category] = {}
        genres: dict[str, Genre] = {}

        for data in BOOKS:
            if session.scalar(select(Book.id).where(Book.isbn == data["isbn"])):
                continue

            author_name = data["author"]
            if author_name not in authors:
                authors[author_name] = session.scalar(
                    select(Author).where(Author.name == author_name)
                ) or Author(name=author_name)
                session.add(authors[author_name])

            publisher_name = data["publisher"]
            if publisher_name not in publishers:
                publishers[publisher_name] = session.scalar(
                    select(Publisher).where(Publisher.name == publisher_name)
                ) or Publisher(name=publisher_name)
                session.add(publishers[publisher_name])

            category_name = data["category"]
            if category_name not in categories:
                categories[category_name] = session.scalar(
                    select(Category).where(Category.name == category_name)
                ) or Category(name=category_name)
                session.add(categories[category_name])

            book_genres = []
            for genre_name in data["genres"]:
                if genre_name not in genres:
                    genres[genre_name] = session.scalar(
                        select(Genre).where(Genre.name == genre_name)
                    ) or Genre(name=genre_name)
                    session.add(genres[genre_name])
                book_genres.append(genres[genre_name])

            session.add(
                Book(
                    title=data["title"],
                    isbn=data["isbn"],
                    description=data["description"],
                    age_limit=data["age_limit"],
                    author=authors[author_name],
                    publisher=publishers[publisher_name],
                    category=categories[category_name],
                    genres=book_genres,
                )
            )
