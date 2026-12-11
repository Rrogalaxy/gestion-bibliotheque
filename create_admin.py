"""Create an administrator account in the SQLite database."""

from getpass import getpass

from sqlalchemy import inspect, text
from sqlalchemy.orm import Session

from classes.database import engine
from classes.librarians import Librarian


def ensure_role_column() -> None:
    """Add the role column to databases created before roles were introduced."""
    columns = {column["name"] for column in inspect(engine).get_columns("librarians")}
    if "role" not in columns:
        with engine.begin() as connection:
            connection.execute(
                text(
                    "ALTER TABLE librarians "
                    "ADD COLUMN role VARCHAR(20) NOT NULL DEFAULT 'librarian'"
                )
            )


def main() -> None:
    ensure_role_column()

    firstname = input("Prénom : ").strip()
    lastname = input("Nom : ").strip()
    email = input("Adresse e-mail : ").strip()
    if not firstname or not lastname or email.count("@") != 1:
        raise SystemExit("Prénom, nom ou adresse e-mail invalide.")

    password = getpass("Mot de passe : ")
    if not password or password != getpass("Confirmer le mot de passe : "):
        raise SystemExit("Le mot de passe est vide ou les confirmations diffèrent.")

    with Session(engine) as session, session.begin():
        existing = session.query(Librarian).filter(Librarian.email.ilike(email)).first()
        if existing:
            raise SystemExit("Un compte utilise déjà cette adresse e-mail.")

        session.add(
            Librarian(
                firstname=firstname,
                lastname=lastname,
                email=email,
                password=password,
                role="admin",
            )
        )

    print(f"Compte administrateur créé pour {email}.")


if __name__ == "__main__":
    main()
