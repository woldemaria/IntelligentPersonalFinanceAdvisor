
from sqlalchemy import create_engine, event
from sqlalchemy.engine import make_url

from app.core.config import settings


database_url = make_url(settings.DATABASE_URL)

engine_options = {
    "pool_pre_ping": True,
}

if database_url.get_backend_name() == "sqlite":
    engine_options["connect_args"] = {
        "check_same_thread": False,
        "timeout": 30,
    }

engine = create_engine(
    settings.DATABASE_URL,
    **engine_options,
)


if database_url.get_backend_name() == "sqlite":

    @event.listens_for(engine, "connect")
    def enable_sqlite_foreign_keys(
        dbapi_connection,
        connection_record,
    ):
        """
        Enable foreign-key enforcement for every SQLite connection.
        """

        cursor = dbapi_connection.cursor()

        try:
            cursor.execute("PRAGMA foreign_keys=ON")
        finally:
            cursor.close()
