// Shared helpers for the live UI probes. Run via: node <probe>.mjs (from apps/web,
// so NODE_PATH resolves the repo's playwright install).
import { chromium } from "playwright";
import fs from "node:fs";
import path from "node:path";

const HERE = path.dirname(new URL(import.meta.url).pathname);
const OUT = path.join(HERE, "out");
fs.mkdirSync(OUT, { recursive: true });

export const BASE = process.env.QA_BASE_URL || "http://127.0.0.1:5173";
export const EMAIL = process.env.QA_EMAIL || "";
export const PASSWORD = process.env.QA_PASSWORD || "";

let shotN = 0;
let failures = 0;
const probe = path.basename(process.argv[1] || "probe", ".mjs");

export function pass(msg) { console.log(`PASS ${probe}: ${msg}`); }
export function skip(msg) { console.log(`SKIP ${probe}: ${msg}`); }
export function fail(msg) { failures++; console.log(`FAIL ${probe}: ${msg}`); }
export function check(cond, msg) { cond ? pass(msg) : fail(msg); }
export async function shot(page, name) {
  const f = path.join(OUT, `${probe}-${String(++shotN).padStart(2, "0")}-${name}.png`);
  await page.screenshot({ path: f, fullPage: false });
  console.log(`SHOT ${f}`);
}
export function done() {
  if (failures) { console.log(`RESULT ${probe}: ${failures} FAIL`); process.exit(1); }
  console.log(`RESULT ${probe}: ok`);
  process.exit(0);
}

export async function newContext(browser, opts = {}) {
  const context = await browser.newContext({ viewport: { width: 1280, height: 900 }, ...opts });
  const errors = [];
  context.on("page", (p) => p.on("pageerror", (e) => errors.push(String(e))));
  return { context, errors };
}

export async function login(context, email = EMAIL, password = PASSWORD) {
  if (!email || !password) { fail("QA_EMAIL/QA_PASSWORD not set"); done(); }
  const page = await context.newPage();
  await page.goto(`${BASE}/`, { waitUntil: "domcontentloaded" });
  await page.fill("#auth-email", email);
  await page.fill("#auth-password", password);
  await page.getByRole("button", { name: /sign in|log in|تسجيل/i }).first().click();
  await page.waitForFunction(() => !!localStorage.getItem("a30_access_token") || !!localStorage.getItem("access_token"), { timeout: 20000 }).catch(() => {});
  await page.waitForLoadState("networkidle", { timeout: 20000 }).catch(() => {});
  return page;
}

export async function launch() {
  return chromium.launch({ headless: !process.env.HEADFUL });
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
