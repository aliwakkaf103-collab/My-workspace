import { chromium } from "@playwright/test";

const apiConfigUrl =
  process.env.A30_API_ANALYTICS_CONFIG_URL ||
  "https://a30-ai-platform-api.onrender.com/api/v1/analytics/config";
const webUrl =
  process.env.A30_WEB_URL || "https://a30-ai-executive.pages.dev";
const timeoutMs = Number(process.env.A30_POSTHOG_SMOKE_TIMEOUT_MS || 480_000);

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

async function waitForApiConfig() {
  const deadline = Date.now() + timeoutMs;
  let lastStatus = "not requested";

  while (Date.now() < deadline) {
    try {
      const response = await fetch(apiConfigUrl, {
        headers: { accept: "application/json" },
        signal: AbortSignal.timeout(12_000),
        cache: "no-store",
      });
      lastStatus = `HTTP ${response.status}`;
      if (response.ok) {
        const payload = await response.json();
        const config = payload?.data ?? payload;
        if (
          config?.enabled === true &&
          typeof config.project_token === "string" &&
          config.project_token.trim().length > 10 &&
          typeof config.host === "string" &&
          config.host.startsWith("https://")
        ) {
          return { host: config.host };
        }
        lastStatus = "API returned analytics disabled or incomplete configuration";
      }
    } catch (error) {
      lastStatus = error instanceof Error ? error.message : String(error);
    }
    await sleep(10_000);
  }

  throw new Error(`Timed out waiting for the public analytics config endpoint (${lastStatus}).`);
}

const config = await waitForApiConfig();
const browser = await chromium.launch({ headless: true });
const pageErrors = [];

try {
  const context = await browser.newContext({
    viewport: { width: 1365, height: 900 },
    serviceWorkers: "block",
  });
  const page = await context.newPage();
  const posthogNetwork = [];

  page.on("pageerror", (error) => pageErrors.push(error.message));
  page.on("request", (request) => {
    if (request.url().includes("posthog")) {
      const url = new URL(request.url());
      posthogNetwork.push({
        kind: "request",
        origin: url.origin,
        path: url.pathname,
        method: request.method(),
      });
    }
  });
  page.on("response", (response) => {
    if (response.url().includes("posthog")) {
      const url = new URL(response.url());
      posthogNetwork.push({
        kind: "response",
        origin: url.origin,
        path: url.pathname,
        status: response.status(),
      });
    }
  });
  page.on("requestfailed", (request) => {
    if (request.url().includes("posthog")) {
      const url = new URL(request.url());
      posthogNetwork.push({
        kind: "failed",
        origin: url.origin,
        path: url.pathname,
        reason: request.failure()?.errorText || "request failed",
      });
    }
  });

  const appResponse = await page.goto(webUrl, {
    waitUntil: "domcontentloaded",
    timeout: 60_000,
  });
  if (!appResponse || appResponse.status() >= 400) {
    throw new Error(`The deployed web app returned ${appResponse?.status() ?? "no response"}.`);
  }

  await page.waitForFunction(
    () => {
      const client = window.posthog;
      return Boolean(
        client &&
          client.__loaded === true &&
          typeof client.get_distinct_id === "function" &&
          typeof client.get_distinct_id() === "string" &&
          client.get_distinct_id().length > 0,
      );
    },
    null,
    { timeout: 45_000 },
  );

  const runtime = await page.evaluate(() => ({
    title: document.title,
    hasDistinctId: Boolean(window.posthog.get_distinct_id()),
    hasSessionId: Boolean(window.posthog.get_session_id()),
    optedOut: window.posthog.has_opted_out_capturing(),
    captureType: typeof window.posthog.capture,
  }));

  await page.evaluate(() => {
    window.posthog.capture(
      "a30_live_integration_smoke_test",
      {
        source: "github_actions_live_browser",
        integration: "posthog",
        $process_person_profile: false,
      },
      { send_instantly: true },
    );
  });
  await page.waitForTimeout(15_000);

  const expectedOrigin = new URL(config.host).origin;
  const accepted = posthogNetwork.find(
    (entry) =>
      entry.kind === "response" &&
      entry.origin === expectedOrigin &&
      entry.status >= 200 &&
      entry.status < 300,
  );

  if (!accepted) {
    throw new Error(
      `No successful PostHog ingestion response was observed. Configured origin: ${expectedOrigin}; SDK: ${JSON.stringify(runtime)}; observed network: ${JSON.stringify(posthogNetwork)}`,
    );
  }
  if (pageErrors.length > 0) {
    throw new Error(`The app emitted browser errors: ${pageErrors.join(" | ")}`);
  }

  console.log(
    JSON.stringify(
      {
        result: "passed",
        appStatus: appResponse.status(),
        appTitle: runtime.title,
        posthogHost: config.host,
        sdkLoaded: true,
        distinctIdPresent: runtime.hasDistinctId,
        sessionIdPresent: runtime.hasSessionId,
        optedOut: runtime.optedOut,
        ingestionStatus: accepted.status,
        ingestionPath: accepted.path,
        event: "a30_live_integration_smoke_test",
        personProfileProcessing: false,
      },
      null,
      2,
    ),
  );
} finally {
  await browser.close();
}
