"""Personal-schema DB adapter (shared Supabase project, one schema per student).

Used only when SUPABASE_URL is empty and DB_HOST / DB_USER / DB_PASSWORD / DB_SCHEMA are set.
It connects with the student's own DB account (psycopg, TLS) and reads/writes ONLY
{DB_SCHEMA}.poc_chunks and {DB_SCHEMA}.poc_match_chunks — never the public schema and never the
service role key. It mirrors the two supabase-py calls the PoC uses:

    db.table("poc_chunks").upsert(rows).execute()
    db.rpc("poc_match_chunks", {"query_embedding": vec, "match_count": 4}).execute().data
"""
from __future__ import annotations

import os
from types import SimpleNamespace

REQUIRED = ("DB_HOST", "DB_USER", "DB_PASSWORD", "DB_SCHEMA")
TABLE, RPC = "poc_chunks", "poc_match_chunks"


def enabled() -> bool:
    """Personal mode: no Supabase REST URL, but every personal DB setting is present."""
    return not (os.getenv("SUPABASE_URL") or "").strip() and all((os.getenv(k) or "").strip() for k in REQUIRED)


def _vector_literal(vec) -> str:
    return "[" + ",".join(repr(float(x)) for x in vec) + "]"


class _Call:
    def __init__(self, fn):
        self._fn = fn

    def execute(self):
        return SimpleNamespace(data=self._fn())


class _Table:
    def __init__(self, db: "PersonalDb", name: str):
        if name != TABLE:
            raise ValueError("personal DB mode only writes poc_chunks")
        self._db = db

    def upsert(self, rows: list[dict]) -> _Call:
        return _Call(lambda: self._db._upsert(rows))


def check_account(user: str, schema: str) -> None:
    """Fail closed unless the DB account is the student's own account for this schema.

    Expected shape (course convention): DB_USER = "ax2_<id>_user.<project-ref>", DB_SCHEMA = "ax2_<id>".
    Nothing is sent to the database when this check fails.
    """
    role = (user or "").split(".")[0]
    if not role.startswith("ax2_") or not role.endswith("_user") or role[:-len("_user")] != (schema or ""):
        raise ValueError("HOLD: personal DB account/schema mismatch")


class PersonalDb:
    def __init__(self, *, timeout_s: float = 15):
        self.schema = os.environ["DB_SCHEMA"].strip()
        check_account(os.environ["DB_USER"].strip(), self.schema)
        self.timeout_s = int(timeout_s)

    def _connect(self):
        import psycopg
        conn = psycopg.connect(host=os.environ["DB_HOST"], port=os.getenv("DB_PORT", "5432"),
                               dbname=os.getenv("DB_NAME", "postgres"), user=os.environ["DB_USER"],
                               password=os.environ["DB_PASSWORD"], sslmode=os.getenv("DB_SSLMODE", "require"),
                               connect_timeout=self.timeout_s)
        return conn

    def table(self, name: str) -> _Table:
        return _Table(self, name)

    def rpc(self, name: str, args: dict) -> _Call:
        if name != RPC:
            raise ValueError("personal DB mode only supports poc_match_chunks (legacy retrieval)")
        return _Call(lambda: self._match(args["query_embedding"], int(args.get("match_count", 4))))

    def _upsert(self, rows: list[dict]) -> list[dict]:
        from psycopg import sql
        stmt = sql.SQL("INSERT INTO {}.poc_chunks (id, source, page, content, embedding) "
                       "VALUES (%s, %s, %s, %s, %s::extensions.vector) "
                       "ON CONFLICT (id) DO UPDATE SET source = EXCLUDED.source, page = EXCLUDED.page, "
                       "content = EXCLUDED.content, embedding = EXCLUDED.embedding").format(sql.Identifier(self.schema))
        with self._connect() as conn, conn.cursor() as cur:
            cur.executemany(stmt, [(r["id"], r["source"], r["page"], r["content"], _vector_literal(r["embedding"]))
                                   for r in rows])
        return [{"id": r["id"]} for r in rows]

    def _match(self, vec, match_count: int) -> list[dict]:
        from psycopg import sql
        from psycopg.rows import dict_row
        stmt = sql.SQL("SELECT id, source, page, content, similarity "
                       "FROM {}.poc_match_chunks(%s::extensions.vector, %s)").format(sql.Identifier(self.schema))
        with self._connect() as conn, conn.cursor(row_factory=dict_row) as cur:
            cur.execute(stmt, (_vector_literal(vec), match_count))
            return [dict(r) for r in cur.fetchall()]
