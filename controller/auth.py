# Title : Auth
# Author : theolaederach (Théo Läderach),KayrosSteelhand (Louan Baconnier)
# Last edit :
# Description : Handles accounts management and users authentification.

from sqlalchemy import insert, select

from classes.librarians import Librarian
from controller.connection import execute_insert, execute_select


def getAllLibrarians():
    """
    Get all the id and name of the librarians

    Args :
        engine (Engine): the instance to connect with

    Return :
        Unknown
    """
    stmt = select(
        Librarian.id, Librarian.lastname, Librarian.firstname, Librarian.email
    )
    return execute_select(stmt)


def verifyPassword(input: str, id: int):
    """
    Verify if the password entered by the user is the same as the one stored inside de DB.

    Args:
        input (string): the password written by the user.
        id (int): the index of the current Librarian in the DB.

    Return :
        (Boolean) ->True if the password is correct, False if the password is incorrect.
    """
    stmt = select(Librarian.password).where(Librarian.id == id)
    password = execute_select(stmt)
    return input == password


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
