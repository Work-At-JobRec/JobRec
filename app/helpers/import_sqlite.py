"""
<<<<<<< HEAD
Import a local SQLite database into PostgreSQL, including its explicit primary keys.
"""

from os import environ

from dotenv import load_dotenv
from sqlalchemy import cast, func, select
from sqlalchemy.dialects.postgresql import REGCLASS
from sqlalchemy.engine import Connection

from jobrec.db import Base, make_engine
import jobrec.job_store as _job_store
import jobrec.skill_detection as _skill_detection
import jobrec.openaiapi as _openaiapi


def sync_postgres_sequences(connection: Connection) -> None:
    """Advance each imported PostgreSQL sequence to the table's current maximum ID."""
    for table in Base.metadata.sorted_tables:
        column = table.autoincrement_column
        if column is None:
            continue

        sequence = connection.execute(
            select(func.pg_get_serial_sequence(table.fullname, column.name))
        ).scalar_one()
        if sequence is None:
            raise RuntimeError(
                f"No PostgreSQL sequence found for {table.name}.{column.name}"
            )

        max_id = connection.execute(select(func.max(column))).scalar_one_or_none()
        connection.execute(
            select(
                func.setval(
                    cast(sequence, REGCLASS),
                    1 if max_id is None else max_id,
                    max_id is not None,
                )
            )
        )


def main() -> None:
    load_dotenv()
    engine_sqlite = make_engine("sqlite:///user_skills.db")
    database_url = environ.get("DATABASE_URL")
    if not database_url:
        raise RuntimeError("DATABASE_URL must point to a PostgreSQL database")
    engine_postgres = make_engine(database_url)
    if engine_postgres.dialect.name != "postgresql":
        raise RuntimeError("DATABASE_URL must point to a PostgreSQL database")

    with engine_sqlite.connect() as conn_sqlite:
        with engine_postgres.begin() as conn_postgres:
            for table in Base.metadata.sorted_tables:
                print(f"processing table {table.name}")
                for row in conn_sqlite.execute(select(*table.c)).mappings():
                    conn_postgres.execute(table.insert().values(dict(row)))

            sync_postgres_sequences(conn_postgres)


if __name__ == "__main__":
    main()
