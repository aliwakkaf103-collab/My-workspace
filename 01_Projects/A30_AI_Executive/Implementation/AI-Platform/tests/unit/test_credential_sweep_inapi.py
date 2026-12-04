import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
for pkg in ("apps/api", "apps/worker", "packages/domain", "packages/contracts", "packages/policies", "packages/providers"):
    p = str(ROOT_DIR / pkg)
    if p not in sys.path:
        sys.path.insert(0, p)

from app.services import credential_sweep as cs


def test_disabled_by_default(monkeypatch):
    monkeypatch.delenv("A30_CREDENTIAL_SWEEP_IN_API", raising=False)
    monkeypatch.setattr(cs, "_thread_started", False)
    assert cs.start_in_api_sweeper() is False


def test_default_is_dry_run(monkeypatch):
    seen = {}

    def fake(*, dry_run=True, margin_days=14):
        seen["dry_run"] = dry_run
        return {"total": 3, "deleted": {"refresh_tokens": 3}}

    monkeypatch.setattr(cs, "sweep_expired_credentials", fake)
    monkeypatch.delenv("A30_CREDENTIAL_SWEEP_APPLY", raising=False)
    assert cs.run_sweep_once_safely()["total"] == 3
    assert seen["dry_run"] is True
    monkeypatch.setenv("A30_CREDENTIAL_SWEEP_APPLY", "1")
    cs.run_sweep_once_safely()
    assert seen["dry_run"] is False


def test_failure_never_raises(monkeypatch):
    def boom(**_):
        raise RuntimeError("x")

    monkeypatch.setattr(cs, "sweep_expired_credentials", boom)
    assert cs.run_sweep_once_safely() is None
