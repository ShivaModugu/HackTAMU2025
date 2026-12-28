from pathlib import Path

import mysql.connector
from dotenv import dotenv_values


BACKEND_DIR = Path(__file__).resolve().parent
SQL_FILE = BACKEND_DIR / "sql" / "local_dev.sql"
DATABASE_NAME = "toyota_sense"
LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1"}


def iter_sql_statements(script):
    delimiter = ";"
    pending_lines = []

    for line in script.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("--"):
            continue
        if stripped.upper().startswith("DELIMITER "):
            if pending_lines:
                raise ValueError("DELIMITER changed before the prior SQL statement ended")
            delimiter = stripped.split(None, 1)[1]
            continue

        pending_lines.append(line)
        statement = "\n".join(pending_lines).strip()
        if statement.endswith(delimiter):
            sql = statement[:-len(delimiter)].strip()
            if sql:
                yield sql
            pending_lines = []

    if pending_lines:
        raise ValueError("SQL script ended before the final statement delimiter")


def main():
    config = dotenv_values(BACKEND_DIR / ".env")

    db_host = (config.get("DB_HOST") or "127.0.0.1").strip()
    if db_host.lower() not in LOCAL_HOSTS:
        raise SystemExit(
            "Refusing to initialize a non-local database. "
            "Set DB_HOST to localhost, 127.0.0.1, or ::1."
        )

    app_user = config.get("DB_USER")
    app_password = config.get("DB_PASSWORD")
    admin_user = config.get("DB_ADMIN_USER") or app_user
    admin_password = config.get("DB_ADMIN_PASSWORD") or app_password
    account_host = config.get("DB_ACCOUNT_HOST") or "localhost"
    port = int(config.get("DB_PORT") or "3306")
    if not app_user or not app_password or not admin_user or not admin_password:
        raise SystemExit(
            "Set DB_USER and DB_PASSWORD in backend/.env. "
            "If that account cannot create databases/users, also set "
            "DB_ADMIN_USER and DB_ADMIN_PASSWORD to a local MySQL admin account."
        )

    connection = None
    cursor = None
    try:
        connection = mysql.connector.connect(
            host=db_host,
            port=port,
            user=admin_user,
            password=admin_password,
            connection_timeout=10,
            autocommit=True,
        )
        cursor = connection.cursor()
        script = SQL_FILE.read_text(encoding="utf-8")
        for statement in iter_sql_statements(script):
            cursor.execute(statement)

        cursor.execute(
            "CREATE USER IF NOT EXISTS %s@%s IDENTIFIED BY %s",
            (app_user, account_host, app_password),
        )
        cursor.execute(
            f"GRANT SELECT, INSERT, EXECUTE ON `{DATABASE_NAME}`.* TO %s@%s",
            (app_user, account_host),
        )
    except mysql.connector.Error as error:
        raise SystemExit(f"Local MySQL setup failed: {error}") from error
    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None:
            connection.close()

    print(
        f"Local database '{DATABASE_NAME}' is ready with the vehicle table, "
        "stored procedures, and sample rows."
    )


if __name__ == "__main__":
    main()
