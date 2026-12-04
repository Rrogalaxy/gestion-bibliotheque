from collections.abc import Sequence
from typing import Any

from sqlalchemy import Insert, Row, Select

from classes.database import engine


def execute_select(statement: Select) -> Sequence[Row[Any]]:
    """
    Execute a SELECT statement and return all the resulting rows.

    Args :
        statement (Select[Any]): the SELECT statement to execute.

    Return :
        The fetched rows (Sequence[Row[Any]])
    """
    # open a connection, closed automatically at the end of the block
    with engine.connect() as conn:
        return conn.execute(statement).fetchall()


def execute_insert(statement: Insert):
    """
    Execute an INSERT  statement and return all the resulting rows.

    Args :
        statement (Select[Any]): the SELECT statement to execute.

    Return :
        The fetched rows (Sequence[Row[Any]])
    """
    with engine.connect() as conn:
        compiled = statement.compile()
        conn.execute(statement)
        conn.commit()
        return compiled.params
