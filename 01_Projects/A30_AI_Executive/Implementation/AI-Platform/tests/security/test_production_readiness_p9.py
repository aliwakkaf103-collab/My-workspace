from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

ROOT_DIR = Path(__file__).resolve().parents[2]
for p in [
    ROOT_DIR / "apps" / "api",
    ROOT_DIR / "packages" / "domain",
    ROOT_DIR / "packages" / "contracts",
    ROOT_DIR / "packages" / "policies",
    ROOT_DIR / "packages" / "providers",
    ROOT_DIR / "apps" / "worker",
]:
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))


class TestProductionReadinessP9(unittest.TestCase):
    _ENV_KEYS = ("DATABASE_URL", "APP_ENV", "APP_SECRET_KEY")

    def setUp(self) -> None:
        # Save/restore process env: this module-level app reads APP_SECRET_KEY and
        # DATABASE_URL at import time, and leaking our values breaks later test
        # files in the same worker (e.g. tests/unit/test_google_signin.py).
        self._saved_env = {k: os.environ.get(k) for k in self._ENV_KEYS}
        self.tmp_dir = tempfile.TemporaryDirectory()
        os.environ["DATABASE_URL"] = f"sqlite:///{Path(self.tmp_dir.name) / 'p9_test.db'}"
        os.environ["APP_ENV"] = "development"
        os.environ["APP_SECRET_KEY"] = "test-p9-secret-key-at-least-32-chars-long"

        from app.db import init_db
        from app.main import app
        from app.observability import metrics
        from app.rate_limit import api_rate_limiter, auth_rate_limiter

        metrics.reset()
        api_rate_limiter.reset()
        auth_rate_limiter.reset()
        init_db()
        self.client = TestClient(app)

    def tearDown(self) -> None:
        self.tmp_dir.cleanup()
        for k, v in self._saved_env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

    def test_01_liveness_readiness_prometheus_and_trace_header(self) -> None:
        live = self.client.get("/api/v1/livez")
        self.assertEqual(live.status_code, 200)
        self.assertEqual(live.json()["data"]["status"], "alive")
        self.assertTrue(live.headers.get("X-Trace-Id"))

        ready = self.client.get("/api/v1/readyz")
        self.assertEqual(ready.status_code, 200)
        self.assertEqual(ready.json()["data"]["status"], "ready")

        self.assertEqual(self.client.get("/api/v1/metrics/prometheus").status_code, 401)  # closed by default
        with patch.dict(os.environ, {"A30_PROMETHEUS_PUBLIC": "1"}):
            prom = self.client.get("/api/v1/metrics/prometheus")
        self.assertEqual(prom.status_code, 200)
        self.assertIn("text/plain", prom.headers.get("content-type", ""))
        self.assertIn("a30_platform_counter_total", prom.text)
        self.assertIn('metric="http_requests_total"', prom.text)

    def test_02_auth_rate_limiter_enforces_429(self) -> None:
        from app.rate_limit import auth_rate_limiter

        auth_rate_limiter.reset()
        original_max = auth_rate_limiter.max_requests
        auth_rate_limiter.max_requests = 3
        try:
            for _ in range(3):
                r = self.client.post("/api/v1/auth/session", json={"email": "nobody@example.com", "password": "wrong"})
                self.assertEqual(r.status_code, 401)
            blocked = self.client.post("/api/v1/auth/session", json={"email": "nobody@example.com", "password": "wrong"})
            self.assertEqual(blocked.status_code, 429)
            self.assertEqual(blocked.json()["error"]["code"], "RATE_LIMITED")
            self.assertIn("Retry-After", blocked.headers)
        finally:
            auth_rate_limiter.max_requests = original_max
            auth_rate_limiter.reset()

    def test_03_ci_cd_compose_monitoring_and_backup_files_present_and_hardened(self) -> None:
        # The live CI is the repo-root workflow; an inner .github/workflows directory never runs on GitHub.
        repo_root = next(p for p in ROOT_DIR.parents if (p / ".github" / "workflows").is_dir())
        ci = (repo_root / ".github" / "workflows" / "a30-source-validation.yml").read_text(encoding="utf-8")
        self.assertIn("pip-audit", ci)
        self.assertIn("gitleaks", ci)
        self.assertIn("aquasec/trivy:0.76.2", ci)
        self.assertIn("Container configuration security scan (Trivy)", ci)
        self.assertIn("docker run", ci)
        self.assertIn("npm run build", ci)
        self.assertIn("assembleDebug", ci)
        key_step = ci.split("- name: Create and mask ephemeral API signing key", 1)[1].split("- name:", 1)[0]
        self.assertIn("::add-mask::", key_step)
        self.assertIn('echo "APP_SECRET_KEY=$APP_SECRET_KEY" >> "$GITHUB_ENV"', key_step)
        self.assertNotIn("print('APP_SECRET_KEY='", key_step)

        prod_compose = (ROOT_DIR / "infra" / "containers" / "docker-compose.prod.yml").read_text(encoding="utf-8")
        self.assertIn("internal: true", prod_compose)
        self.assertIn("runtime: runsc", prod_compose)
        self.assertIn("no-new-privileges:true", prod_compose)
        self.assertIn("read_only: true", prod_compose)
        # Every service must carry no-new-privileges:true, not just some (N10 review).
        services_block = prod_compose.split("\nnetworks:", 1)[0]
        blocks: dict[str, list[str]] = {}
        current = None
        for line in services_block.splitlines():
            if line.startswith("  ") and not line.startswith("    ") and line.strip().endswith(":"):
                current = line.strip()[:-1]
                blocks[current] = []
            elif current is not None:
                blocks[current].append(line)
        self.assertGreaterEqual(len(blocks), 10, f"expected every compose service parsed, got {sorted(blocks)}")
        for svc, body in blocks.items():
            self.assertIn("no-new-privileges:true", "\n".join(body), f"{svc} lacks no-new-privileges")

        nginx_conf = (ROOT_DIR / "infra" / "nginx" / "nginx.prod.conf").read_text(encoding="utf-8")
        self.assertIn("Strict-Transport-Security", nginx_conf)
        self.assertIn("limit_req_zone", nginx_conf)

        prom_cfg = (ROOT_DIR / "infra" / "monitoring" / "prometheus.yml").read_text(encoding="utf-8")
        self.assertIn("/api/v1/metrics/prometheus", prom_cfg)
        alerts = (ROOT_DIR / "infra" / "monitoring" / "alert_rules.yml").read_text(encoding="utf-8")
        self.assertIn("SocIncidentsSpike", alerts)

        dash = json.loads((ROOT_DIR / "infra" / "monitoring" / "grafana" / "dashboards" / "a30_platform_overview.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(dash["panels"]), 4)

        self.assertTrue((ROOT_DIR / "infra" / "backup" / "backup_postgres.sh").exists())
        self.assertTrue((ROOT_DIR / "infra" / "backup" / "restore_postgres.sh").exists())
        self.assertTrue((ROOT_DIR / "infra" / "scripts" / "verify_gvisor.sh").exists())
        self.assertTrue((ROOT_DIR / "docs" / "DISASTER_RECOVERY.md").exists())
        self.assertTrue((ROOT_DIR / "docs" / "PRODUCTION_DEPLOYMENT_GUIDE.md").exists())
        self.assertTrue((ROOT_DIR.parents[3] / "03_Archive" / "A30_AI_Executive" / "docs-history" / "P9_VALIDATION_REPORT.md").exists())

    def test_04_membership_rls_migration_downgrade_never_disables_isolation(self) -> None:
        migration = (ROOT_DIR / "migrations" / "versions" / "0009_tenant_membership_rls.py").read_text(encoding="utf-8")
        downgrade = migration.split("def downgrade() -> None:", 1)[1]
        self.assertIn("ENABLE ROW LEVEL SECURITY", downgrade)
        self.assertIn("FORCE ROW LEVEL SECURITY", downgrade)
        self.assertNotIn("DISABLE ROW LEVEL SECURITY", downgrade)
        self.assertNotIn("DROP POLICY", downgrade)


if __name__ == "__main__":
    unittest.main()
