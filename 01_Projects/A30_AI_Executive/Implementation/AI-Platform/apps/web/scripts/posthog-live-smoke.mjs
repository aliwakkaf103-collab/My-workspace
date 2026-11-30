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
          return { host: config.host, tokenAvailable: true };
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
let pageErrors = [];

try {
  const context = await browser.newContext({
    viewport: { width: 1365, height: 900 },
    serviceWorkers: "block",
  });
  const page = await context.newPage();
  page.on("pageerror", (error) => pageErrors.push(error.message));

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
    apiHost: window.posthog.get_config("api_host"),
    hasDistinctId: Boolean(window.posthog.get_distinct_id()),
    hasSessionId: Boolean(window.posthog.get_session_id()),
  }));

  if (runtime.apiHost !== config.host) {
    throw new Error(
      `The browser SDK host (${runtime.apiHost}) does not match the API configuration host (${config.host}).`,
    );
  }

  const host = new URL(config.host).hostname;
  const ingestionResponse = page.waitForResponse(
    (response) => {
      const url = new URL(response.url());
      return (
        url.hostname === host &&
        response.request().method() === "POST" &&
        /\/(e|batch|capture)\/?$/.test(url.pathname) &&
        response.status() >= 200 &&
        response.status() < 300
      );
    },
    { timeout: 45_000 },
  );

  await page.evaluate(async () => {
    window.posthog.capture("a30_live_integration_smoke_test", {
      source: "github_actions_live_browser",
      integration: "posthog",
      $process_person_profile: false,
    });
    if (typeof window.posthog.flush === "function") {
      await window.posthog.flush();
    }
  });

  const accepted = await ingestionResponse;
  if (pageErrors.length > 0) {
    throw new Error(`The app emitted browser errors: ${pageErrors.join(" | ")}`);
  }

  console.log(
    JSON.stringify(
      {
        result: "passed",
        appStatus: appResponse.status(),
        appTitle: runtime.title,
        posthogHost: runtime.apiHost,
        sdkLoaded: true,
        distinctIdPresent: runtime.hasDistinctId,
        sessionIdPresent: runtime.hasSessionId,
        ingestionStatus: accepted.status(),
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
