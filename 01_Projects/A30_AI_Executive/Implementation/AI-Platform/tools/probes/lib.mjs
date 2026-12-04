// Shared helpers for the live UI probes. ESM resolves "playwright" from the
// node_modules symlink created in the README setup step (ESM ignores NODE_PATH).
import { chromium } from "playwright";
import fs from "node:fs";
import path from "node:path";

const HERE = path.dirname(new URL(import.meta.url, "file://").pathname);
let BASE = process.env.QA_BASE_URL || "http://127.0.0.1:5173";
let failures = 0;
let shotN = 0;
const probe = path.basename(process.argv[1] || "probe", ".mjs");
fs.mkdirSync(path.join(HERE, "out"), { recursive: true });

export function pass(msg) { console.log(`PASS ${probe}: ${msg}`); }
export function skip(msg) { console.log(`SKIP ${probe}: ${msg}`); }
export function fail(msg) { failures++; console.log(`FAIL ${probe}: ${msg}`); }
export function check(cond, msg) { cond ? pass(msg) : fail(msg); }
export async function shot(page, name) {
  const f = path.join(HERE, "out", `${probe}-${String(++shotN).padStart(2, "0")}-${name}.png`);
  await page.screenshot({ path: f, fullPage: false });
  console.log(`SHOT ${f}`);
}
export function done() {
  if (failures) { console.log(`RESULT ${probe}: ${failures} FAIL`); process.exit(1); }
  console.log(`RESULT ${probe}: ok`);
  process.exit(0);
}
export function base() { return BASE; }

export async function launch() {
  return chromium.launch({ headless: !process.env.HEADFUL, ...(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH, args: ["--no-sandbox"] } : {}) });
}

export async function newContext(browser, opts = {}) {
  const context = await browser.newContext({ viewport: { width: 1280, height: 900 }, ...opts });
  const errors = [];
  context.on("page", (p) => p.on("pageerror", (e) => errors.push(String(e))));
  return { context, errors };
}

// Auth is cookie-based: the login form unmounts on success, so wait for the
// email input to detach. The submit button is localized (دخول / Sign in).
export async function login(context, email = process.env.QA_EMAIL, password = process.env.QA_PASSWORD) {
  if (!email || !password) { fail("QA_EMAIL/QA_PASSWORD not set"); done(); }
  const page = await context.newPage();
  await page.goto(`${BASE}/`, { waitUntil: "domcontentloaded", timeout: 60000 }).catch(() => {});
  // Render's free static site can answer slowly on a cold request: wait, reload once.
  if (!(await page.locator("#auth-email").first().waitFor({ timeout: 25000 }).then(() => true).catch(() => false))) {
    await page.reload({ waitUntil: "domcontentloaded", timeout: 60000 }).catch(() => {});
  }
  await page.fill("#auth-email", email, { timeout: 60000 });
  await page.fill("#auth-password", password);
  await page.getByRole("button", { name: /^(sign in|log in|دخول)$/i }).first().click();
  await page.waitForSelector("#auth-email", { state: "detached", timeout: 20000 }).catch(() => fail("login form did not close - wrong credentials or not a QA account"));
  await page.waitForLoadState("networkidle", { timeout: 20000 }).catch(() => {});
  return page;
}

// The SPA has no routes: screens open through the nav buttons. Names are
// matched in English and Arabic.
export async function gotoScreen(page, nameRe) {
  const btn = page.getByRole("button", { name: nameRe }).first();
  try {
    await btn.waitFor({ state: "visible", timeout: 5000 });
    await btn.click();
    await page.waitForLoadState("networkidle", { timeout: 10000 }).catch(() => {});
    return true;
  } catch {
    return false;
  }
}

// Switch the UI language through the user-menu control (writes the server pref
// via PUT /users/me/preferences). Returns false when the control is missing.
export async function switchLang(page) {
  await page.locator('[data-testid="user-menu"]').first().click();
  const item = page.getByRole("menuitem", { name: /language|اللغة/i }).first();
  try {
    await item.waitFor({ state: "visible", timeout: 4000 });
  } catch {
    return false;
  }
  await Promise.all([
    page.waitForResponse((r) => r.url().includes("/users/me/preferences") && r.request().method() === "PUT", { timeout: 10000 }).catch(() => null),
    item.click(),
  ]);
  return true;
}

// Find the first visible element from several candidate locators.
export async function firstVisible(page, locators, timeout = 4000) {
  for (const loc of locators) {
    try {
      const el = loc.first();
      await el.waitFor({ state: "visible", timeout });
      return el;
    } catch { /* try next */ }
  }
  return null;
}

// API origin for direct calls. The web app and API are different sites, and the
// session is a Bearer token in localStorage (not a cookie), so direct calls run
// inside the page with that token. Override with QA_API_URL.
export function apiBase() {
  if (process.env.QA_API_URL) return process.env.QA_API_URL.replace(/\/+$/, "");
  return BASE.includes("127.0.0.1") || BASE.includes("localhost") ? "http://127.0.0.1:8000/api/v1" : "https://a30-ai-platform-api.onrender.com/api/v1";
}
export async function apiCall(page, method, path, body) {
  // One retry: the free API can drop the first request while waking.
  for (let attempt = 0; ; attempt++) {
    try { return await apiCallOnce(page, method, path, body); } catch (e) { if (attempt >= 1) throw e; await page.waitForTimeout(4000); }
  }
}
async function apiCallOnce(page, method, path, body) {
  return page.evaluate(async ({ url, method, body }) => {
    const token = localStorage.getItem("a30_access_token") || "";
    const csrf = localStorage.getItem("a30_csrf_token") || "";
    const res = await fetch(url, { method, headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}`, ...(csrf ? { "X-CSRF-Token": csrf } : {}) }, body: body === undefined ? undefined : JSON.stringify(body) });
    let data = null; try { data = await res.json(); } catch {}
    return { status: res.status, data };
  }, { url: `${apiBase()}${path}`, method, body });
}
