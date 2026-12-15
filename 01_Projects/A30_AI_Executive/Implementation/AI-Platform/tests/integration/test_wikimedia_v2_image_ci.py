"""Manual GitHub-hosted image smoke for the exact Wikimedia review branch.

The existing A30 Postgres workflow discovers this test. No service deployment,
artifact upload, production credential or public ingress is used. Test-created
containers live on a disposable bridge. Only the API binds a host loopback port.
"""
from __future__ import annotations

from contextlib import ExitStack
import os
from pathlib import Path
import re
import secrets
import subprocess
import tempfile
import time
from urllib.parse import urlsplit

import httpx
import pytest


REF = "refs/heads/ci/a30-wikimedia-v2-0acfa108"
WORKFLOW_TAIL = f"/.github/workflows/a30-postgres-tests.yml@{REF}"
APP_TREE = Path("01_Projects/A30_AI_Executive/Implementation/AI-Platform")
BUILD_INPUTS = (
    "requirements.txt", "requirements-constraints.txt", "apps/api", "apps/worker",
    "packages", "migrations", "infra/backup", "infra/containers/Dockerfile.api",
)
COMMAND = "arabic wikipedia monthly views: 2024-01"
SOURCE = [{"kind": "external_provider_reply", "label": "Wikimedia Analytics API"}]
LOCAL = [{"kind": "public_lookup_status", "label": "A30 public lookup"}]


class SmokeFailure(RuntimeError):
    """Only fixed, public step labels belong in this exception."""


def require(condition: bool, label: str) -> None:
    if not condition:
        raise SmokeFailure(label)


def fixture_only(environment: dict[str, str]) -> bool:
    """No local/default-branch/fork-PR or self-hosted execution."""
    return (
        environment.get("GITHUB_ACTIONS") == "true"
        and environment.get("GITHUB_EVENT_NAME") == "workflow_dispatch"
        and environment.get("RUNNER_ENVIRONMENT") == "github-hosted"
        and environment.get("RUNNER_OS") == "Linux"
        and environment.get("RUNNER_ARCH") == "X64"
        and environment.get("GITHUB_REF") == REF
        and environment.get("GITHUB_WORKFLOW_REF", "").endswith(WORKFLOW_TAIL)
    )


def run_step(args, label, *, env, cwd=None, output=None, timeout=60, capture=False):
    """Never print commands, container logs, stderr or a returned response body."""
    try:
        result = subprocess.run(
            args, cwd=cwd, env=env, stderr=subprocess.DEVNULL,
            stdout=subprocess.PIPE if capture else output if output is not None else subprocess.DEVNULL,
            check=False, timeout=timeout,
        )
    except (OSError, subprocess.TimeoutExpired):
        raise SmokeFailure(label) from None
    require(result.returncode == 0, label)
    return result.stdout.decode("ascii", "replace").strip() if capture else None


def archive_build_context(repository, root, env, expected_sha):
    require(bool(re.fullmatch(r"[0-9a-f]{40}", expected_sha)), "Missing GitHub source SHA")
    actual = run_step(["git", "rev-parse", "HEAD"], "Could not read checked-out source", env=env, cwd=repository, capture=True)
    require(actual == expected_sha, "Checked-out source SHA differs from the dispatched SHA")
    archive = root / "build.tar"
    with archive.open("wb") as output:
        run_step(["git", "archive", "HEAD", "--", *(str(APP_TREE / path) for path in BUILD_INPUTS)],
                 "Could not archive the tracked build inputs", env=env, cwd=repository, output=output)
    run_step(["tar", "-xf", str(archive), "-C", str(root)], "Could not prepare the build context", env=env)
    return root / APP_TREE


def local_base(published):
    m = re.fullmatch(r"127[.]0[.]0[.]1:([1-9][0-9]{0,4})", published)
    require(bool(m and int(m[1]) <= 65535), "API was not bound solely to a loopback port")
    return "http://" + published


def api_request(client, label, method, path, expected, **kwargs):
    try:
        result = client.request(method, path, **kwargs)
        require(result.status_code == expected, label)
        value = result.json()["data"]
        require(isinstance(value, dict), label)
        return value
    except (httpx.HTTPError, KeyError, TypeError, ValueError):
        raise SmokeFailure(label) from None


def wait_for_ready(base, seconds=35):
    require(urlsplit(base).hostname == "127.0.0.1", "Refused non-loopback API endpoint")
    deadline = time.monotonic() + seconds
    with httpx.Client(base_url=base, timeout=2, trust_env=False) as client:
        while time.monotonic() < deadline:
            try:
                state = api_request(client, "API readiness request failed", "GET", "/api/v1/readyz", 200)
                if state.get("db") == "ok" and type(state.get("worker_heartbeat_age_seconds")) is int and state.get("degraded") == []:
                    return
            except SmokeFailure:
                pass
            time.sleep(0.35)
    raise SmokeFailure("Built API and embedded worker did not become ready")


def new_user(client, slug):
    creds = {"email": slug + "@example.test", "password": secrets.token_urlsafe(24) + "*a4"}
    api_request(client, "Fixture registration failed", "POST", "/api/v1/auth/register", 201,
                json={**creds, "display_name": slug, "tenant_slug": slug, "tenant_name": slug})
    login = api_request(client, "Fixture authentication failed", "POST", "/api/v1/auth/session", 200, json=creds)
    headers = {"Authorization": "Bearer " + login["access_token"]}
    projects = api_request(client, "Fixture projects unavailable", "GET", "/api/v1/projects", 200, headers=headers)
    chat = api_request(client, "Fixture conversation unavailable", "POST", "/api/v1/conversations", 201,
                       headers=headers, json={"project_id": projects["items"][0]["id"]})
    return login["tenant_id"], login["user_id"], headers, f"/api/v1/conversations/{chat['id']}/messages"


def reply(client, user, text, expected, sources):
    data = api_request(client, "Fixture conversation request failed", "POST", user[3], 202,
                       headers=user[2], json={"content": text})
    require(expected in data.get("reply_content", "") and data.get("reply_sources") == sources,
            "Unexpected Wikimedia result or source classification")


def run_image_smoke(repository, root, env, expected_sha):
    context = archive_build_context(repository, root, env, expected_sha)
    label = "a30-ci-smoke-" + secrets.token_hex(8)
    network, image = label + "-net", label + ":test"
    pg, redis = label + "-pg", label + "-redis"
    pg_admin, pg_app = secrets.token_hex(24), secrets.token_hex(24)
    admin_url = f"postgresql://postgres:{pg_admin}@pg:5432/pilot_ci"
    runtime = {
        "APP_ENV": "production", "APP_SECRET_KEY": secrets.token_hex(32),
        "CORS_ALLOWED_ORIGINS": "https://canary.example.test", "A30_LOCKDOWN": "false",
        "A30_REQUIRE_REGISTRATION_CODE": "false", "MODEL_PROVIDER": "openai",
        # Production-mode boot requires a nonempty value, not a real credential.
        # For proxy-aware clients, refuse HTTP egress except the fixed public source.
        "OPENAI_API_KEY": "synthetic-placeholder",
        "HTTP_PROXY": "http://127.0.0.1:1", "HTTPS_PROXY": "http://127.0.0.1:1",
        "ALL_PROXY": "http://127.0.0.1:1", "NO_PROXY": "wikimedia.org",
        "DATABASE_URL": f"postgresql://ai_app_user:{pg_app}@pg:5432/pilot_ci",
        "REDIS_URL": "redis://redis:6379/0", "A30_EMBEDDED_WORKER": "1",
    }

    def docker(*args, step, timeout=60, capture=False):
        return run_step(["docker", *args], step, env=env, timeout=timeout, capture=capture)

    def cleanup(*args):
        try:
            docker(*args, step="Could not remove an owned scratch resource", timeout=30)
        except SmokeFailure:
            # All names are owned by this test and the hosted job VM is ephemeral.
            pass

    def temporary_env(name, values):
        p = root / (name + ".env")
        require(all("\n" not in value and "\r" not in value for value in values.values()), "Invalid fixture environment value")
        with open(p, "x", opener=lambda path, flags: os.open(path, flags, 0o600)) as stream:
            stream.writelines(f"{key}={value}\n" for key, value in values.items())
        return str(p)

    def start(stack, name, container_image, *command, flags=(), variables=None):
        env_args = ["--env-file", temporary_env(name, variables)] if variables else []
        docker("create", "--name", name, "--network", network, "--log-driver", "none",
               *env_args, *flags, container_image, *command, step="Could not create scratch container")
        stack.callback(cleanup, "rm", "-f", name)
        docker("start", name, step="Could not start scratch container")

    with ExitStack() as cleanup_all:
        docker("build", "--tag", image, "--file", str(context / "infra/containers/Dockerfile.api"),
               str(context), step="A30 Dockerfile build failed", timeout=660)
        cleanup_all.callback(cleanup, "image", "rm", "-f", image)
        docker("network", "create", network, step="Could not create scratch bridge")
        cleanup_all.callback(cleanup, "network", "rm", network)
        start(cleanup_all, pg, "pgvector/pgvector:pg16", flags=("--network-alias", "pg"),
              variables={"POSTGRES_PASSWORD": pg_admin, "POSTGRES_DB": "pilot_ci"})
        start(cleanup_all, redis, "redis:7-alpine", "redis-server", "--save", "", "--appendonly", "no",
              flags=("--network-alias", "redis"))
        for attempt in range(35):
            try:
                docker("exec", pg, "pg_isready", "-h", "127.0.0.1", "-U", "postgres", "-d", "pilot_ci",
                       step="Scratch PostgreSQL is not ready", timeout=3)
                break
            except SmokeFailure:
                if attempt == 34:
                    raise
                time.sleep(0.35)
        docker("exec", pg, "psql", "-U", "postgres", "-d", "pilot_ci", "-v", "ON_ERROR_STOP=1",
               "-c", "CREATE EXTENSION vector; CREATE EXTENSION pgcrypto;", step="Scratch extensions failed")
        migration_name = label + "-migrate"
        cleanup_all.callback(cleanup, "rm", "-f", migration_name)
        migration_env = {**runtime, "DATABASE_URL": admin_url, "POSTGRES_APP_PASSWORD": pg_app,
                         "A30_EMBEDDED_WORKER": "0"}
        docker("run", "--rm", "--name", migration_name, "--network", network, "--log-driver", "none",
               "--env-file", temporary_env(migration_name, migration_env),
               image, "alembic", "-c", "migrations/alembic.ini", "upgrade", "head",
               step="Scratch migrations failed", timeout=100)

        def boot(stack, stage, settings):
            name = label + "-" + stage
            start(stack, name, image, flags=("--publish", "127.0.0.1::8000"), variables={**runtime, **settings})
            base = local_base(docker("port", name, "8000/tcp", step="Could not inspect the local API port", capture=True))
            wait_for_ready(base)
            return httpx.Client(base_url=base, timeout=14, trust_env=False)

        with ExitStack() as stack, boot(stack, "off", {"A30_PUBLIC_PROVIDER_LOOKUPS": "0"}) as c:
            pilot, other = new_user(c, "ci-pilot"), new_user(c, "ci-other")
            reply(c, pilot, COMMAND, "not enabled", LOCAL)
        settings = {"A30_PUBLIC_PROVIDER_LOOKUPS": "1", "A30_PUBLIC_PROVIDER_ALLOWLIST": "wiki-ar-pageviews",
                    "A30_PUBLIC_PROVIDER_PILOT_TENANT_ID": pilot[0], "A30_PUBLIC_PROVIDER_PILOT_USER_ID": pilot[1]}
        with ExitStack() as stack, boot(stack, "on", settings) as c:
            reply(c, other, COMMAND, "not enabled", LOCAL)
            reply(c, pilot, "arabic wikipedia monthly views: 2014-01", "No verified", LOCAL)
            reply(c, pilot, COMMAND, "265,926,355", SOURCE)
        with ExitStack() as stack, boot(stack, "rollback", {**settings, "A30_PUBLIC_PROVIDER_LOOKUPS": "0"}) as c:
            reply(c, pilot, COMMAND, "not enabled", LOCAL)


def test_wikimedia_v2_built_image_in_manual_public_ci():
    if not fixture_only(os.environ):
        pytest.skip("Only the explicitly dispatched Wikimedia review branch can run this smoke")
    repository = Path(__file__).resolve().parents[6]
    with tempfile.TemporaryDirectory(prefix="a30-image-smoke-") as tmp:
        root = Path(tmp)
        env = {"PATH": "/usr/local/bin:/usr/bin:/bin", "HOME": tmp, "DOCKER_CONFIG": tmp,
               "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null"}
        try:
            run_image_smoke(repository, root, env, os.environ.get("GITHUB_SHA", ""))
        except SmokeFailure as error:
            pytest.fail(str(error), pytrace=False)
        except Exception:
            pytest.fail("Unexpected scratch smoke error; raw diagnostics withheld", pytrace=False)
