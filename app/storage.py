"""Where the entries are kept.

For now: a Python list in memory. Simple, and it forgets everything when
the app restarts. That is fine for this stage.

The rest of the app only uses the functions below. Later in the semester
this file can be replaced by one that keeps the entries somewhere else.
As long as the function names stay the same, main.py does not change.
"""

"""Where the entries are kept: in a Postgres database.

This file replaces app/storage.py of stage 1. The functions have the same
names as in the in-memory version, so main.py hardly changes:

    all_entries()                  all entries, oldest first
    add_entry(**fields)            store a new entry, return it with its id
    get_entry(entry_id)            one entry, or None
    update_entry(entry_id, **fields)
                                   change some fields, return the entry, or None
    delete_entry(entry_id)         remove it, return True if it was there
    ping()                         raise an error if the database does not answer

Each entry is stored as one JSON document (column "data"). Your entries can
have any fields: add a field to your form, and it is stored too, without
changing the table. Call the functions with keyword arguments, as the
template does: add_entry(thing="Salad", person="Alex").

Where the database is, and how to log in, comes from outside, in the
environment variable DATABASE_URL, for example
    postgresql://<user>:<password>@<host>:5432/<database>

Needs one line in requirements.txt:
    psycopg[binary]==3.3.9
"""

import os

import psycopg
from psycopg.types.json import Jsonb

TABLE = """
CREATE TABLE IF NOT EXISTS entries (
    id   SERIAL PRIMARY KEY,
    data JSONB NOT NULL
)
"""


def _connect():
    """Open a connection. Read DATABASE_URL only now, so a missing value
    shows up as a clear error at the first database call."""
    conn = psycopg.connect(
        os.environ["DATABASE_URL"], connect_timeout=3, autocommit=True
    )
    # Cheap, and it keeps the app working when it gets a fresh, empty database.
    conn.execute(TABLE)
    return conn


def _entry(row):
    """Turn a database row (id, data) into the dictionary the app uses."""
    return {"id": row[0], **row[1]}


def create_table():
    """Optional: call it once at start-up to fail early if the database is missing."""
    with _connect():
        pass


def all_entries():
    """Return all entries, oldest first."""
    with _connect() as conn:
        rows = conn.execute("SELECT id, data FROM entries ORDER BY id").fetchall()
    return [_entry(row) for row in rows]


def add_entry(**fields):
    """Store a new entry and return it, with its id."""
    with _connect() as conn:
        row = conn.execute(
            "INSERT INTO entries (data) VALUES (%s) RETURNING id, data", [Jsonb(fields)]
        ).fetchone()
    return _entry(row)


def get_entry(entry_id):
    """Return one entry, or None if there is no entry with this id."""
    with _connect() as conn:
        row = conn.execute(
            "SELECT id, data FROM entries WHERE id = %s", [entry_id]
        ).fetchone()
    return _entry(row) if row else None


def update_entry(entry_id, **fields):
    """Change the given fields of one entry and return it, or None if it does not exist.
    Fields you do not pass stay as they are."""
    with _connect() as conn:
        row = conn.execute(
            "UPDATE entries SET data = data || %s WHERE id = %s RETURNING id, data",
            [Jsonb(fields), entry_id],
        ).fetchone()
    return _entry(row) if row else None


def delete_entry(entry_id):
    """Remove one entry. Return True if it was there, False if not."""
    with _connect() as conn:
        cur = conn.execute("DELETE FROM entries WHERE id = %s", [entry_id])
    return cur.rowcount > 0


def ping():
    """Raise an error if the database does not answer. Not needed in stage 2."""
    with psycopg.connect(os.environ["DATABASE_URL"], connect_timeout=3) as conn:
        conn.execute("SELECT 1")


def save_score(new_score):
    """Store one finished games's score and return the current highscore."""
    add_entry(score=new_score)
    return get_high_score()


def get_high_score():
    """Returns the highest score stored so far, 0 if there is none."""
    return max((entry["score"] for entry in all_entries()), default=0)
