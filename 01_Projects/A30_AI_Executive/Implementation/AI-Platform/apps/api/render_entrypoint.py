from __future__ import annotations

import os
import signal
import subprocess
import sys
import time
from urllib.parse import quote, unquote, urlsplit, urlunsplit


def _stop_process(process: subprocess.Popen[bytes] | None) -> None:
    if process is None or process.poll() is not None:
        return
    process.terminate()
    try:
        process.wait(timeout=10)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait(timeout=5)


def _resolve_database_config(environ: dict[str, str]) -> tuple[str, str, str, str, str, str, bool]:
    """Resolve migration and restricted-runtime URLs without requiring the retired source DB after cutover."""
    password = environ.get("POSTGRES_APP_PASSWORD", "")
    if len(password) < 24:
        raise SystemExit("POSTGRES_APP_PASSWORD must be configured before starting the API")

    neon_url = environ.get("A30_NEON_MIGRATION_URL", "").strip()
    if neon_url:
        parsed = urlsplit(neon_url)
        if parsed.scheme not in {"postgres", "postgresql"} or not parsed.hostname:
            raise SystemExit("A30_NEON_MIGRATION_URL is not a valid PostgreSQL URL")
        database = unquote(parsed.path.lstrip("/"))
        if not database:
            raise SystemExit("A30_NEON_MIGRATION_URL must include a database name")
        return (
            environ.get("MIGRATION_DATABASE_URL", "").strip(),
            neon_url,
            parsed.hostname,
            str(parsed.port or 5432),
            database,
            password,
            True,
        )

    # Legacy single-database mode is retained for non-Neon environments only.
    source_url = environ.get("MIGRATION_DATABASE_URL", "").strip()
    host = environ.get("DB_HOST", "").strip()
    port = environ.get("DB_PORT", "5432").strip()
    database = environ.get("DB_NAME", "").strip()
    if not source_url.startswith(("postgres://", "postgresql://")):
        raise SystemExit("MIGRATION_DATABASE_URL must be a PostgreSQL connection string")
    if not host or not database:
        raise SystemExit("Database runtime host/name are incomplete")
    return source_url, source_url, host, port, database, password, False


def main() -> None:
    source_url, migration_url, app_host, app_port, database, password, neon_mode = _resolve_database_config(os.environ)

    if neon_mode:
        from infra.backup.migrate_render_to_neon import migrate_render_to_neon

        # This is a no-op after the verified migration marker exists; the source
        # URL may then be absent because the old Render database has expired.
        migrate_render_to_neon(source_url, migration_url, password)

    parsed_migration = urlsplit(migration_url)
    app_netloc = (
        "ai_app_user:"
        + quote(password, safe="")
        + "@"
        + (f"[{app_host}]" if ":" in app_host else app_host)
        + ":"
        + app_port
    )
    app_url = urlunsplit(("postgresql", app_netloc, "/" + quote(database, safe=""), parsed_migration.query, ""))

    # Apply schema changes with the managed migration role, then run the API and
    # queue consumer with the restricted ai_app_user role.
    os.environ["DATABASE_URL"] = migration_url
    subprocess.run(
        ["alembic", "-c", "migrations/alembic.ini", "upgrade", "head"],
        cwd="/app",
        env=os.environ.copy(),
        check=True,
    )
    os.environ["DATABASE_URL"] = app_url
    child_env = os.environ.copy()

    maintenance_mode = os.environ.get("A30_MAINTENANCE_MODE", "false").lower() in {"1", "true", "yes"}
    worker = None if maintenance_mode else subprocess.Popen(
        [sys.executable, "-m", "worker.main"],
        cwd="/app",
        env=child_env,
    )
    api = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "app.main:app",
            "--host",
            "0.0.0.0",  # nosec B104 - intentional container bind behind Render ingress.
            "--port",
            os.environ.get("PORT", "10000"),
        ],
        cwd="/app",
        env=child_env,
    )

    stopping = False

    def request_stop(_signum: int, _frame: object) -> None:
        nonlocal stopping
        stopping = True

    signal.signal(signal.SIGTERM, request_stop)
    signal.signal(signal.SIGINT, request_stop)

    try:
        while not stopping:
            api_code = api.poll()
            if api_code is not None:
                raise SystemExit(api_code)
            if not maintenance_mode and worker is not None and worker.poll() is not None:
                print("Background worker exited; restarting queue consumer", flush=True)
                worker = subprocess.Popen(
                    [sys.executable, "-m", "worker.main"],
                    cwd="/app",
                    env=child_env,
                )
            time.sleep(2)
    finally:
        _stop_process(api)
        _stop_process(worker)


if __name__ == "__main__":
    main()
