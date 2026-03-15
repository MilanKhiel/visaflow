from contextlib import contextmanager
from typing import Generator, Optional

from psycopg2.pool import SimpleConnectionPool

from app.shared.config import settings

_pool: Optional[SimpleConnectionPool] = None


def init_db_pool() -> None:
    global _pool
    if _pool is None:
        _pool = SimpleConnectionPool(
            minconn=1,
            maxconn=10,
            dsn=settings.postgres_dsn,
        )


def close_db_pool() -> None:
    global _pool
    if _pool is not None:
        _pool.closeall()
        _pool = None


@contextmanager
def get_conn() -> Generator:
    if _pool is None:
        init_db_pool()

    if _pool is None:
        raise RuntimeError("Database pool could not be initialized")

    conn = _pool.getconn()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        _pool.putconn(conn)
