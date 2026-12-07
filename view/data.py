"""Modèle de données en mémoire + données d'exemple tirées de la maquette.

Remplacez la classe Store par votre accès base de données (SQLite, etc.) :
l'interface graphique n'utilise que les méthodes publiques de Store.
"""

from __future__ import annotations

import itertools
from dataclasses import dataclass
from datetime import date, datetime, timedelta

TODAY = date.today()
OUT_OF_SERVICE_MAX = 3  # état ≤ 3/10 → hors d'usage

DAYS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
MONTHS = [
    "janvier",
    "février",
    "mars",
    "avril",
    "mai",
    "juin",
    "juillet",
    "août",
    "septembre",
    "octobre",
    "novembre",
    "décembre",
]


def d(offset: int) -> date:
    return TODAY + timedelta(days=offset)


def fmt(dt) -> str:
    return dt.strftime("%d.%m.%Y") if dt else "—"


def fr_long(dt: date) -> str:
    return f"{DAYS[dt.weekday()]} {dt.day} {MONTHS[dt.month - 1]} {dt.year}"


def parse_date(text: str):
    for pattern in ("%d.%m.%Y", "%d/%m/%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(text.strip(), pattern).date()
        except ValueError:
            continue
    return None


def condition_info(c: int):
    """(libellé, type de tag) d'après l'échelle 1–10 de la maquette."""
    if c >= 10:
        return "Neuf", "neuf"
    if c >= 8:
        return "Bon état", "bon"
    if c >= 6:
        return "Usé", "use"
    if c >= 4:
        return "Abîmé", "abime"
    return "Hors d’usage", "hs"


# ── Entités ───────────────────────────────────────────────────────────────────
@dataclass
class Reader:
    id: int
    first: str
    last: str
    email: str
    address: str
    since: date

    @property
    def full(self):
        return f"{self.first} {self.last}"


@dataclass
class Book:
    id: int
    title: str
    author: str
    publisher: str
    kind: str  # Roman / BD / Nouvelle
    condition: int  # 1–10


@dataclass
class Loan:
    id: int
    book_id: int
    reader_id: int
    borrowed: date
    due: date
    returned: date | None = None
    condition_back: int | None = None

    @property
    def active(self):
        return self.returned is None

    @property
    def overdue(self):
        return self.active and TODAY > self.due

    @property
    def was_late(self):
        return self.returned is not None and self.returned > self.due

    @property
    def days_late(self):
        ref = self.returned or TODAY
        return max(0, (ref - self.due).days)


@dataclass
class Order:
    id: int
    title: str
    author: str
    publisher: str
    ordered: date


@dataclass
class Librarian:
    id: int
    first: str
    last: str
    email: str
    role: str  # "admin" | "librarian"
    title: str  # libellé affiché (Administratrice, Bibliothécaire…)
    password: str
    last_login: str = "—"

    @property
    def full(self):
        return f"{self.first} {self.last}"

    @property
    def is_admin(self):
        return self.role == "admin"


CATALOGUE = [
    ("Les Ombres de Novembre", "Éditions Lumen", "Claire Dumont"),
    ("Un Été à Bellevue", "Maison Aurore", "Sophie Berger"),
    ("Le Marchand de Sable", "Atelier Bleu", "Paul Girard"),
    ("Terre de Sel", "Presses du Rhône", "Lucas Vernet"),
    ("Carnet de Voyage", "Éditions du Lac", "Hélène Roux"),
    ("La Rivière Muette", "Éditions Lumen", "Inès Fontaine"),
    ("Étoiles Mortes", "Atelier Bleu", "Julien Marchetti"),
    ("Le Grand Détour", "Maison Aurore", "Mathieu Perrin"),
]

DEFAULT_PASSWORD = "1234"  # mot de passe de démonstration pour tous les profils


# ── Store ─────────────────────────────────────────────────────────────────────
class Store:
    def __init__(self):
        self._ids = itertools.count(1)
        self.readers: list[Reader] = []
        self.books: list[Book] = []
        self.loans: list[Loan] = []
        self.orders: list[Order] = []
        self.librarians: list[Librarian] = []
        self._seed()

    # -- lookups
    def reader(self, rid):
        return next((r for r in self.readers if r.id == rid), None)

    def book(self, bid):
        return next((b for b in self.books if b.id == bid), None)

    def book_available(self, bid):
        return not any(l.book_id == bid and l.active for l in self.loans)

    def active_count(self, rid):
        return sum(1 for l in self.loans if l.reader_id == rid and l.active)

    def overdue_count(self, rid):
        return sum(1 for l in self.loans if l.reader_id == rid and l.overdue)

    # -- loan lists
    def loans_overdue(self):
        return sorted((l for l in self.loans if l.overdue), key=lambda l: l.due)

    def loans_current(self):
        return sorted(
            (l for l in self.loans if l.active and not l.overdue), key=lambda l: l.due
        )

    def loans_returned(self):
        return sorted(
            (l for l in self.loans if not l.active),
            key=lambda l: l.returned,
            reverse=True,
        )

    def loans_of_reader(self, rid):
        return sorted(
            (l for l in self.loans if l.reader_id == rid),
            key=lambda l: l.borrowed,
            reverse=True,
        )

    # -- loans
    def add_loan(self, book_id, reader_id, borrowed, due):
        self.loans.append(Loan(next(self._ids), book_id, reader_id, borrowed, due))

    def return_loan(self, loan: Loan, condition: int):
        loan.returned = TODAY
        loan.condition_back = condition
        self.book(loan.book_id).condition = condition

    # -- readers
    def add_reader(self, first, last, email, address):
        self.readers.append(Reader(next(self._ids), first, last, email, address, TODAY))

    def update_reader(self, reader: Reader, **values):
        for k, v in values.items():
            setattr(reader, k, v)

    def delete_reader(self, reader: Reader):
        self.readers.remove(reader)
        self.loans = [l for l in self.loans if l.reader_id != reader.id]

    # -- books
    def add_book(self, title, author, publisher, kind, condition=10):
        self.books.append(
            Book(next(self._ids), title, author, publisher, kind, condition)
        )

    def delete_book(self, book: Book):
        self.books.remove(book)

    # -- orders
    def add_order(self, title, author, publisher):
        self.orders.append(Order(next(self._ids), title, author, publisher, TODAY))

    def receive_order(self, order: Order):
        self.orders.remove(order)
        self.add_book(order.title, order.author, order.publisher, "Roman", 10)

    # -- librarians
    def add_librarian(self, first, last, email, role, password):
        title = "Administrateur" if role == "admin" else "Bibliothécaire"
        self.librarians.append(
            Librarian(next(self._ids), first, last, email, role, title, password)
        )

    def delete_librarian(self, lib: Librarian):
        self.librarians.remove(lib)

    def check_password(self, lib: Librarian, password: str):
        return lib.password == password

    # -- seed
    def _seed(self):
        readers = [
            ("Emma", "Rochat", "Rue du Lac 12, 1003 Lausanne", date(2025, 3, 12)),
            ("Noah", "Favre", "Avenue des Alpes 7, 1820 Montreux", d(-500)),
            ("Léa", "Monnier", "Chemin des Vignes 3, 1110 Morges", d(-420)),
            ("Hugo", "Bonvin", "Rue de la Gare 25, 1400 Yverdon", d(-380)),
            ("Chloé", "Perret", "Place du Marché 4, 1800 Vevey", d(-300)),
            ("Louis", "Girod", "Route de Berne 58, 1010 Lausanne", d(-250)),
            ("Manon", "Baud", "Rue du Midi 9, 1260 Nyon", d(-200)),
            ("Nathan", "Cuendet", "Rue Centrale 14, 1530 Payerne", d(-120)),
        ]
        for first, last, address, since in readers:
            email = (
                f"{first}.{last}@exemple.ch".lower().replace("é", "e").replace("è", "e")
            )
            self.readers.append(
                Reader(next(self._ids), first, last, email, address, since)
            )

        books = [
            ("Les Heures Grises", "Claire Dumont", "Éditions du Lac", "Roman", 9),
            ("Le Jardin des Cendres", "Julien Marchetti", "Maison Aurore", "Roman", 10),
            ("Marée Basse", "Sophie Berger", "Presses du Rhône", "Nouvelle", 7),
            ("Rouge Horizon", "Inès Fontaine", "Atelier Bleu", "BD", 8),
            ("Nuits de Brume", "Lucas Vernet", "Éditions Lumen", "Roman", 9),
            ("Le Phare Oublié", "Hélène Roux", "Éditions du Lac", "Roman", 5),
            ("La Dernière Saison", "Mathieu Perrin", "Maison Aurore", "Roman", 10),
            ("Petites Histoires du Soir", "Paul Girard", "Atelier Bleu", "Nouvelle", 8),
            ("Lettres à Personne", "Claire Dumont", "Presses du Rhône", "Nouvelle", 6),
            ("Les Chroniques d’Aldéra", "Inès Fontaine", "Éditions Lumen", "BD", 9),
            ("Quai n° 9", "Hélène Roux", "Éditions du Lac", "Roman", 5),
            ("Cartes Postales", "Mathieu Perrin", "Maison Aurore", "Nouvelle", 10),
        ]
        for title, author, publisher, kind, cond in books:
            self.books.append(
                Book(next(self._ids), title, author, publisher, kind, cond)
            )

        by_title = {b.title: b for b in self.books}
        by_name = {r.full: r for r in self.readers}

        def loan(title, name, borrowed, due, returned=None, cond=None):
            self.loans.append(
                Loan(
                    next(self._ids),
                    by_title[title].id,
                    by_name[name].id,
                    d(borrowed),
                    d(due),
                    d(returned) if returned is not None else None,
                    cond,
                )
            )

        # en cours / en retard
        loan("Les Heures Grises", "Emma Rochat", -30, -16)
        loan("Le Jardin des Cendres", "Noah Favre", -26, -12)
        loan("Marée Basse", "Léa Monnier", -23, -9)
        loan("Quai n° 9", "Manon Baud", -15, -1)
        loan("La Dernière Saison", "Manon Baud", -12, 2)
        loan("Petites Histoires du Soir", "Nathan Cuendet", -10, 4)
        loan("Lettres à Personne", "Emma Rochat", -8, 6)
        loan("Les Chroniques d’Aldéra", "Léa Monnier", -7, 7)
        # rendus
        loan("Marée Basse", "Léa Monnier", -50, -36, -30, 8)
        loan("Rouge Horizon", "Hugo Bonvin", -52, -38, -45, 9)
        loan("Nuits de Brume", "Chloé Perret", -56, -42, -50, 10)
        loan("Le Phare Oublié", "Louis Girod", -60, -46, -44, 6)
        loan("Cartes Postales", "Nathan Cuendet", -75, -61, -60, 8)
        loan("Le Jardin des Cendres", "Hugo Bonvin", -40, -26, -27, 10)
        loan("La Dernière Saison", "Chloé Perret", -45, -31, -33, 10)
        loan("Petites Histoires du Soir", "Louis Girod", -47, -33, -30, 8)
        loan("Nuits de Brume", "Emma Rochat", -60, -46, -47, 9)
        loan("Marée Basse", "Emma Rochat", -80, -66, -63, 7)
        loan("Rouge Horizon", "Emma Rochat", -100, -86, -88, 10)
        loan("Cartes Postales", "Emma Rochat", -130, -116, -114, 8)

        for title, publisher, author, off in [
            ("Aube Rouge", "Atelier Bleu", "Julien Marchetti", -1),
            ("Le Cartographe", "Éditions Lumen", "Paul Girard", -2),
            ("Silence d’Hiver", "Maison Aurore", "Claire Dumont", -3),
            ("Les Heures Bleues", "Presses du Rhône", "Sophie Berger", -4),
            ("Autour du Lac", "Éditions du Lac", "Hélène Roux", -7),
        ]:
            self.orders.append(Order(next(self._ids), title, author, publisher, d(off)))

        for first, last, role, title in [
            ("Marie", "Lambert", "admin", "Administratrice"),
            ("Thomas", "Keller", "librarian", "Bibliothécaire"),
            ("Sarah", "Dupuis", "librarian", "Bibliothécaire"),
            ("Julien", "Morel", "librarian", "Bibliothécaire"),
            ("Camille", "Roy", "librarian", "Bibliothécaire"),
        ]:
            self.librarians.append(
                Librarian(
                    next(self._ids),
                    first,
                    last,
                    f"{first}.{last}@bibliotheque.ch".lower(),
                    role,
                    title,
                    DEFAULT_PASSWORD,
                    last_login=fmt(d(-3)),
                )
            )
