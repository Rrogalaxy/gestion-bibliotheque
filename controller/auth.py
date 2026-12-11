# Title : Auth
# Author : theolaederach (Théo Läderach),KayrosSteelhand (Louan Baconnier)
# Last edit :
# Description : Handles accounts management and users authentification.

from sqlalchemy import insert, select

from classes.librarians import Librarian
from controller.connection import execute_insert, execute_select


def getAllLibrarians():
    """
    Return the id and public profile information of every librarian.
    """
    stmt = select(
        Librarian.id,
        Librarian.lastname,
        Librarian.firstname,
        Librarian.email,
        Librarian.role,
    ).order_by(Librarian.id)
    return execute_select(stmt)


def verifyPassword(input: str, id: int) -> bool:
    """
    Check whether the supplied password matches the librarian's stored password.
    """
    stmt = select(Librarian.id).where(
        Librarian.id == id, Librarian.password == input
    )
    return bool(execute_select(stmt))


def createAccount(lastname: str, firstname: str, email: str, password_hashed: str):
    """
    Create a new librarians and store into the db.

    Args :
        lasname (str): the lastname of the new librarian
        firstname (str): the firstname
        email (str): the email
        password_hashed (str): the password, prehashed.
            This function won't hash the password. You have to do it before.
    Return :
        The infos of the new librarian (dict)
    """
    stmt = insert(Librarian).values(
        lastname=lastname, firstname=firstname, email=email, password=password_hashed
    )
    return execute_insert(stmt)
