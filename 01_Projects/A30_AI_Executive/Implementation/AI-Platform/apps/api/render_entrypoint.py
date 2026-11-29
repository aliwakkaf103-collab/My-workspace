from __future__ import annotations

import os
import signal
import subprocess
import sys
import time
from urllib.parse import quote


def _stop_process(process: subprocess.Popen[bytes] | None) -> None:
    if process is None or process.poll() is not None:
        return
    process.terminate()
    try:
        process.wait(timeout=10)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait(timeout=5)


def main() -> None:
    migration_url = os.environ.get("MIGRATION_DATABASE_URL", "").strip()
    password = os.environ.get("POSTGRES_APP_PASSWORD", "")
    host = os.environ.get("DB_HOST", "").strip()
    port = os.environ.get("DB_PORT", "5432").strip()
    database = os.environ.get("DB_NAME", "").strip()

    if not migration_url.startswith(("postgres://", "postgresql://")):
        raise SystemExit("MIGRATION_DATABASE_URL must be a Render PostgreSQL connection string")
    if len(password) < 24 or not host or not database:
        raise SystemExit("Database runtime credentials are incomplete")

    app_url = (
        "postgresql://ai_app_user:"
        + quote(password, safe="")
        + "@"
        + host
        + ":"
        + port
        + "/"
        + quote(database, safe="")
    )

    # Apply schema changes with the managed database owner, then run both
    # API and queue consumer with the restricted ai_app_user role.
    os.environ["DATABASE_URL"] = migration_url
    subprocess.run(
        ["alembic", "-c", "migrations/alembic.ini", "upgrade", "head"],
        cwd="/app",
        env=os.environ.copy(),
        check=True,
    )
    os.environ["DATABASE_URL"] = app_url
    child_env = os.environ.copy()

    worker = subprocess.Popen(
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
            # Render routes ingress to the container; loopback would make the API unreachable.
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
            if worker.poll() is not None:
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
