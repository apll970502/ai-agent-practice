"""Start the local API (127.0.0.1:8000) with the personal-schema CRUD test enabled (AX 2기 Supabase STEP 10).

The DB password is typed once (hidden) and kept only in this process's memory; it is never written to disk or printed.
The connection is checked first with the same assertion as db_crud_test.py, so a wrong password fails before the
server starts. Everything else (/api/query MOCK, agent, documents) runs exactly as with plain uvicorn.

Usage (Starter Kit folder):
  .\\.venv\\Scripts\\python.exe scripts\\run_crud_local.py --schema ax2_myid --project-ref <ref>
"""
import argparse
import os
import sys
from getpass import getpass
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
POOLER_HOST = "aws-0-ap-southeast-2.pooler.supabase.com"
ATTEMPTS = 3


def check(cfg: dict) -> None:
    import psycopg
    with psycopg.connect(host=cfg["CRUD_DB_HOST"], port=int(cfg["CRUD_DB_PORT"]), dbname="postgres",
                         user=cfg["CRUD_DB_USER"], password=cfg["CRUD_DB_PASSWORD"], sslmode="require",
                         connect_timeout=10) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT current_user, current_schema()")
            row = cur.fetchone()
    expected = (cfg["CRUD_DB_USER"].split(".", 1)[0], cfg["CRUD_DB_SCHEMA"])
    if row != expected:
        raise SystemExit(f"Account or schema mismatch: {row} != {expected}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--schema", required=True, help="personal schema, e.g. ax2_myid")
    parser.add_argument("--project-ref", required=True, help="Supabase project ref of the shared project")
    parser.add_argument("--host", default=POOLER_HOST)
    parser.add_argument("--db-port", default="5432")
    parser.add_argument("--port", type=int, default=8000, help="local API port (Vite proxies /api to 8000)")
    args = parser.parse_args()

    cfg = {"CRUD_DB_ENABLED": "1", "CRUD_DB_SCHEMA": args.schema, "CRUD_DB_HOST": args.host,
           "CRUD_DB_PORT": args.db_port, "CRUD_DB_USER": f"{args.schema}_user.{args.project_ref}"}
    for attempt in range(1, ATTEMPTS + 1):
        cfg["CRUD_DB_PASSWORD"] = getpass("DB Password: ")
        try:
            check(cfg)
            break
        except SystemExit:
            raise
        except Exception as exc:  # noqa: BLE001 - driver messages can echo connection details; print the type only
            print(f"DB CONNECTION FAILED ({type(exc).__name__}) — 비밀번호를 다시 입력하세요 ({attempt}/{ATTEMPTS})")
    else:
        raise SystemExit("DB CONNECTION FAILED: 3회 실패. 비밀번호나 계정 상태를 튜터에게 확인하세요.")
    print("DB CONNECTION PASS")

    os.environ.update(cfg)
    sys.path.insert(0, str(KIT))
    os.chdir(KIT)
    import uvicorn
    print(f"CRUD API: http://127.0.0.1:{args.port}/api/crud/items  (Ctrl+C로 종료)")
    uvicorn.run("api.index:app", host="127.0.0.1", port=args.port)


if __name__ == "__main__":
    main()
