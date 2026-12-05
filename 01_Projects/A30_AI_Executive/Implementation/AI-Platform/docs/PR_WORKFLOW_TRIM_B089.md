# B089: PR workflow runtime trim

Date: 2026-12-05. Target: a30-source-validation.yml (the PR gate). Evidence: GitHub Actions API run history (median ~2.8 min over the last 10 runs) plus a read of the workflow.

The workflow already has the big win (preflight change detection skipping heavy jobs on docs-only PRs). Remaining trims, ordered by expected saving:

## 1. Cache the Playwright browser (largest, every web-gate run)

`npx playwright install --with-deps chromium` downloads and apt-installs on every run. Cache `~/.cache/ms-playwright` keyed on the Playwright version from package-lock.json:

```yaml
- uses: actions/cache@0057852bfaa89a56745cba8c7296529d2fc39830 # v4
  with:
    path: ~/.cache/ms-playwright
    key: playwright-${{ hashFiles('01_Projects/A30_AI_Executive/Implementation/AI-Platform/apps/web/package-lock.json') }}
```

`--with-deps` still apt-installs system libraries each run; `npx playwright install-deps --dry-run` output is stable, so the apt layer can be replaced by the cache plus a fast no-op install. Expected saving: 1-2 minutes per web-gate run.

## 2. Drop the PostHog sourcemap upload from PR runs

The workflow triggers on `pull_request` and `workflow_dispatch` only, so every sourcemap upload ships symbols for unmerged code. Move both the upload step and the "Preserve Web symbol bundle" fallback to the post-merge path (a30-android-apk.yml style, push on main) or gate them with `if: github.event_name != 'pull_request'`. Saving: the npx @posthog/cli install + upload time, and it stops polluting PostHog releases with PR builds.

## 3. Move the Playwright MCP CLI pin check out of the gate

`npx --yes @playwright/mcp@0.0.86 --help` verifies a developer-tool install on every PR. It validates nothing about the PR. Move to a weekly or manual workflow. Saving: the npx fetch each run.

## 4. Set retention on the web dist artifact

`a30-workspace-web-dist` uploads on every gate run with no `retention-days` (default 90). The sourcemap fallback already sets 90 deliberately; the dist artifact is a build byproduct - set `retention-days: 7`. This is storage-cost trim, not runtime.

## 5. E2E smoke subset

Covered separately in `GATE_E2E_SUBSET_B088.md`; combined with (1) it is most of the web job's runtime.

## Explicitly not proposed

- Trimming the Python suite from the gate: it is the main correctness signal and already runs in about a minute inside the 2.8-minute median.
- Dropping `npm audit` / pip-audit / Gitleaks / Trivy: security gate, all fast, and B059/B060 stand on them.
- The `security-scans` job's full-history fetch (`fetch-depth: 0`) is needed by Gitleaks; leave it.
