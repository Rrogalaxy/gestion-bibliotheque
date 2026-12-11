# Title : Clients
# Author : theolaederach (Théo Läderach),KayrosSteelhand (Louan Baconnier)
# Last edit :
# Description : Handles clients managements.

from datetime import date

from sqlalchemy import insert, select

from classes.clients import Client
from controller.connection import execute_insert, execute_select


def getAllClients():
    """
    Return the id and public profile information of every client.
    """
    stmt = select(
        Client.id,
        Client.lastname,
        Client.firstname,
        Client.email,
        Client.phone,
        Client.address,
        Client.birthdate,
    ).order_by(Client.id)
    return execute_select(stmt)


def addClient(
    lastname: str, firstname: str, email: str, phone: str, address: str, birthdate: date
):
    """
    Create a new clients and store into the db.

    Args :
        lasname (str): the lastname of the new client
        firstname (str): the firstname
        email (str): the email
        phone (str): the phone number*
        address (str): the address
        birthdate (date): the birthdate
        *: optionnal
    Return :
        The infos of the new client (dict)
    """
    stmt = insert(Client).values(
        lastname=lastname,
        firstname=firstname,
        email=email,
        phone=phone,
        address=address,
        birthdate=birthdate,
    )
    return execute_insert(stmt)
