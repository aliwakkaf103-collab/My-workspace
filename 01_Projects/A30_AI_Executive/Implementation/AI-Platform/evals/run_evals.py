#!/usr/bin/env python3
"""A30 evaluation harness (engine 10, batch 8). See evals/DESIGN.md.

Runs the frozen bilingual caseset against the LOCAL code (never prod, no
account creation, no writes to live services). Tier 1 is pure routing; tier 2
mocks httpx inside live_tools; tier 3 is opt-in and skipped unless a model key
is present. Always exits 0 unless --strict is given (non-blocking report).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path
from unittest.mock import patch

EVALS = Path(__file__).resolve().parent
ROOT = EVALS.parent
for pkg in ("apps/api", "apps/worker", "packages/domain", "packages/contracts", "packages/policies", "packages/providers"):
    p = str(ROOT / pkg)
    if p not in sys.path:
        sys.path.insert(0, p)

AR_INDIC = "٠١٢٣٤٥٦٧٨٩"
RAW_ERROR_MARKERS = ("Traceback", "httpx.", "Exception", "Error:", "status_code")


def caseset_hash() -> str:
    h = hashlib.sha256()
    for f in sorted((EVALS / "cases").glob("*.jsonl")):
        h.update(f.name.encode())
        h.update(f.read_bytes())
    return h.hexdigest()[:16]


def load_cases() -> list[dict]:
    cases = []
    for f in sorted((EVALS / "cases").glob("*.jsonl")):
        for line in f.read_text(encoding="utf-8").splitlines():
            if line.strip():
                cases.append(json.loads(line))
    return cases


class _FakeResp:
    def __init__(self, payload):
        self._p = payload
        self.status_code = 200
        self.content = b"x"

    def json(self):
        return self._p

    @property
    def text(self):
        return json.dumps(self._p, ensure_ascii=False)

    def raise_for_status(self):
        return None


MOCKS = {
    "coingecko_btc": {"coingecko": {"bitcoin": {"usd": 61234, "usd_24h_change": 1.5}}},
    "erapi_usd_eur": {"er-api": {"result": "success", "rates": {"EUR": 0.92}, "time_last_update_utc": "Wed, 09 Dec 2026 00:00:01 +0000"}},
}


def _fake_get(payloads):
    def get(url, params=None, timeout=None, headers=None, follow_redirects=None):
        for marker, payload in payloads.items():
            if marker in url:
                return _FakeResp(payload)
        raise AssertionError(f"unexpected URL in mocked case: {url}")

    return get


def check_output(out: str | None, expect: dict) -> list[str]:
    problems: list[str] = []
    if expect.get("clean_handoff"):
        if out is not None:
            problems.append(f"expected clean handoff (None), got output: {out[:80]!r}")
        return problems
    if out is None:
        problems.append("expected an answer, got None (handoff to the brain)")
        return problems
    for needle in expect.get("output_contains", []):
        if needle not in out:
            problems.append(f"missing {needle!r} in output")
    if expect.get("western_digits") and any(ch in out for ch in AR_INDIC):
        problems.append("output uses Arabic-Indic digits (product decision: Western digits)")
    if expect.get("no_raw_error") and any(m in out for m in RAW_ERROR_MARKERS):
        problems.append("output leaks a raw error marker")
    return problems


def run_case(case: dict, qa, lt) -> dict:
    expect = case["expect"]
    problems: list[str] = []
    actual = None
    if case["tier"] == 1:
        r = qa.route(case["input"])
        actual = r
        if expect.get("no_route"):
            if r is not None:
                problems.append(f"expected no route, got {r}")
        else:
            if r is None:
                problems.append("expected a route, got None")
            else:
                tool, args = r
                if tool != expect["route"]:
                    problems.append(f"route {tool!r} != expected {expect['route']!r}")
                for k, v in (expect.get("args") or {}).items():
                    if args.get(k) != v:
                        problems.append(f"arg {k}={args.get(k)!r} != expected {v!r}")
    elif case["tier"] == 2:
        mock = case["mock"]
        lt._CACHE.clear()
        lt._CALLS.clear()
        if mock == "outage":
            def boom(*a, **k):
                raise lt.httpx.TransportError("simulated outage")

            side = boom
        else:
            side = _fake_get(MOCKS[mock])
        try:
            with patch.object(lt.httpx, "get", side_effect=side):
                out = qa.answer(case["input"])
        except Exception as exc:  # noqa: BLE001 - a raised exception is itself a finding
            out = None
            problems.append(f"raised {type(exc).__name__}: {str(exc)[:80]}")
        actual = out
        problems.extend(check_output(out, expect))
    else:
        problems.append(f"tier {case['tier']} not implemented in this harness")
    return {"id": case["id"], "tier": case["tier"], "lang": case["lang"], "ok": not problems, "problems": problems, "actual": repr(actual)[:160]}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--strict", action="store_true", help="exit 1 on any failure or regression vs the previous run")
    args = ap.parse_args()

    from app import live_tools as lt
    from app import quick_answers as qa

    version = (EVALS / "CASESET_VERSION").read_text(encoding="utf-8").strip()
    chash = caseset_hash()
    cases = load_cases()
    started = time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime())

    results = [run_case(c, qa, lt) for c in cases]
    tier3_skipped = not any(c["tier"] == 3 for c in cases)

    def count(pred):
        return sum(1 for r in results if pred(r))

    per_tier = {}
    for r in results:
        per_tier.setdefault(r["tier"], []).append(r)
    per_lang = {}
    for r in results:
        per_lang.setdefault(r["lang"], []).append(r)

    passed = count(lambda r: r["ok"])
    total = len(results)

    prev = None
    latest_json = EVALS / "reports" / "latest.json"
    if latest_json.exists():
        try:
            prev = json.loads(latest_json.read_text(encoding="utf-8"))
        except ValueError:
            prev = None
    prev_pass = {r["id"] for r in prev["results"] if r["ok"]} if prev else set()
    regressions = [r["id"] for r in results if not r["ok"] and r["id"] in prev_pass]
    fixed = [r["id"] for r in results if r["ok"] and prev and r["id"] not in prev_pass and any(p["id"] == r["id"] for p in prev["results"])]

    lines = [
        f"# A30 eval report - {started}",
        "",
        f"Caseset version {version} (sha256 {chash}), {total} cases. Non-blocking run.",
        "",
        f"**{passed}/{total} passed.**",
        "",
        "| Scope | Passed | Total |",
        "|---|---|---|",
    ]
    for tier in sorted(per_tier):
        rows = per_tier[tier]
        lines.append(f"| tier {tier} | {sum(1 for r in rows if r['ok'])} | {len(rows)} |")
    for lang in sorted(per_lang):
        rows = per_lang[lang]
        lines.append(f"| lang {lang} | {sum(1 for r in rows if r['ok'])} | {len(rows)} |")
    lines.append("")
    lines.append(f"Tier 3 (model output): {'no tier-3 cases in this caseset' if tier3_skipped else 'see cases'}; model checks run only with a key, never against prod.")
    if prev:
        lines.append(f"Delta vs previous report ({prev.get('started', '?')}): {len(regressions)} regressions, {len(fixed)} fixed.")
    else:
        lines.append("No previous report: this is the baseline.")
    if regressions:
        lines.append(f"REGRESSIONS: {regressions}")
    failures = [r for r in results if not r["ok"]]
    if failures:
        lines += ["", "## Failures", ""]
        for r in failures:
            case = next(c for c in cases if c["id"] == r["id"])
            lines.append(f"- `{r['id']}` (tier {r['tier']}, {r['lang']}): input {case['input']!r}")
            for p in r["problems"]:
                lines.append(f"  - {p}")
            lines.append(f"  - actual: {r['actual']}")

    report = "\n".join(lines) + "\n"
    stamp = time.strftime("%Y-%m-%d-%H%M", time.gmtime())
    (EVALS / "reports" / f"{stamp}.md").write_text(report, encoding="utf-8")
    (EVALS / "reports" / "latest.md").write_text(report, encoding="utf-8")
    latest_json.write_text(json.dumps({"started": started, "version": version, "hash": chash, "results": results}, ensure_ascii=False, indent=1), encoding="utf-8")

    print(report)
    if args.strict and (failures or regressions):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
