// Android emulator smoke for the A30 debug APK against PROD. Runs ON the CI runner.
// Drives the app with adb (launch, rotate, background, airplane mode, screenshots)
// and drives the WebView DOM through the debug-only DevTools socket (puppeteer-core).
// Credentials: A30_QA_EMAIL / A30_QA_PASSWORD from repo secrets, never printed.
// Without them the login-dependent steps report SKIP, not PASS.
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import puppeteer from "puppeteer-core";

const OUT = process.env.SMOKE_OUT || "/tmp/smoke";
const PKG = "com.a30.executive";
const EMAIL = process.env.A30_QA_EMAIL || "";
const PASSWORD = process.env.A30_QA_PASSWORD || "";
fs.mkdirSync(OUT, { recursive: true });
const results = [];
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const adb = (...a) => execFileSync("adb", a, { encoding: "utf8", maxBuffer: 64 * 1024 * 1024 }).trim();
const adbq = (...a) => { try { return adb(...a); } catch (e) { return ""; } };
function rec(step, status, note = "") {
  results.push({ step, status, note });
  try { fs.writeFileSync(`${OUT}/results.json`, JSON.stringify(results, null, 2)); } catch (e) { /* ignore */ }
  console.log(`${status} ${step}${note ? ": " + note : ""}`);
}
let shotN = 0;
function shot(name) {
  const f = `${OUT}/${String(++shotN).padStart(2, "0")}-${name}.png`;
  try { fs.writeFileSync(f, execFileSync("adb", ["exec-out", "screencap", "-p"], { maxBuffer: 64 * 1024 * 1024 })); } catch (e) { console.log("screencap failed", name); }
}
const STEP_LIMIT_MS = 300000;
const withLimit = (p, ms, name) => Promise.race([p, new Promise((_, rej) => setTimeout(() => rej(new Error(`step timed out after ${ms / 1000}s`)), ms))]);
async function step(name, fn) {
  try { const note = await withLimit(fn(), STEP_LIMIT_MS, name); if (note === "SKIP") return; rec(name, "PASS", typeof note === "string" ? note : ""); }
  catch (e) { rec(name, "FAIL", String(e.message || e).split("\n")[0].slice(0, 220)); shot("FAIL-" + name.replace(/\W+/g, "-")); }
}
const skip = (name, why) => rec(name, "SKIP", why);

let browser = null, page = null, consoleErrors = [];
async function connect(timeoutMs = 180000) {
  const end = Date.now() + timeoutMs;
  while (Date.now() < end) {
    const socks = adbq("shell", "cat /proc/net/unix").split("\n").map((l) => l.match(/@(webview_devtools_remote_\d+)/)?.[1]).filter(Boolean);
    if (socks.length) {
      adbq("forward", "tcp:9222", `localabstract:${socks[socks.length - 1]}`);
      try {
        browser = await puppeteer.connect({ browserURL: "http://127.0.0.1:9222", defaultViewport: null });
        const pages = await browser.pages();
        page = pages.find((p) => /onrender\.com/.test(p.url())) || pages[0];
        if (page) {
          page.on("pageerror", (e) => consoleErrors.push("pageerror " + String(e.message).slice(0, 150)));
          return;
        }
      } catch (e) { /* retry */ }
    }
    await sleep(2000);
  }
  throw new Error("WebView DevTools socket not reachable");
}
const waitFor = (fn, arg, ms = 60000) => page.waitForFunction(fn, { timeout: ms }, arg);
const text = () => page.evaluate(() => document.body.innerText);
async function clickByText(re) {
  const ok = await page.evaluate((src) => {
    const r = new RegExp(src, "i");
    const b = [...document.querySelectorAll("button,[role=menuitem],a")].find((x) => r.test((x.innerText || x.getAttribute("aria-label") || "").trim()) && x.offsetParent !== null);
    if (b) { b.click(); return true; }
    return false;
  }, re.source);
  return ok;
}
async function openDrawer() {
  await page.evaluate(() => {
    const open = document.querySelector("aside .drawer-head .icon-btn");
    if (open && open.offsetParent !== null) return;
    const burger = document.querySelector("header.topbar button.icon-btn.mobile-only");
    if (burger && burger.offsetParent !== null) burger.click();
  });
  await sleep(500);
}

console.log("device:", adbq("shell", "getprop ro.build.version.release"), "sdk", adbq("shell", "getprop ro.build.version.sdk"));
adbq("shell", "settings", "put", "system", "accelerometer_rotation", "0");
adbq("shell", "settings", "put", "system", "user_rotation", "0");
adbq("logcat", "-c");

await step("1 launch app, site loads", async () => {
  adb("shell", "monkey", "-p", PKG, "-c", "android.intent.category.LAUNCHER", "1");
  await sleep(4000);
  shot("launch-loading");
  await connect();
  await waitFor(() => !!document.querySelector("#auth-email, [data-testid=user-menu]"), null, 180000);
  shot("login-screen");
  const t = await text();
  if (!/v2\.1\.0|دخول|Sign in/i.test(t)) throw new Error("no login text");
});

await step("2 login screen Arabic (RTL)", async () => {
  await page.evaluate(() => localStorage.setItem("ai_pref_lang", "ar"));
  await page.reload({ waitUntil: "domcontentloaded" });
  await waitFor(() => !!document.querySelector("#auth-email"), null, 90000);
  const d = await page.evaluate(() => ({ dir: document.documentElement.dir, lang: document.documentElement.lang, t: document.body.innerText }));
  shot("login-ar");
  if (d.dir !== "rtl" || !/[\u0600-\u06FF]/.test(d.t)) throw new Error(`dir=${d.dir}`);
  return `dir=${d.dir}`;
});
await step("3 login screen English (LTR)", async () => {
  await page.evaluate(() => localStorage.setItem("ai_pref_lang", "en"));
  await page.reload({ waitUntil: "domcontentloaded" });
  await waitFor(() => !!document.querySelector("#auth-email"), null, 90000);
  const d = await page.evaluate(() => ({ dir: document.documentElement.dir, t: document.body.innerText }));
  shot("login-en");
  if (d.dir !== "ltr" || !/Sign In/i.test(d.t)) throw new Error(`dir=${d.dir}`);
  const google = await page.evaluate(() => /Google/i.test(document.body.innerText));
  return google ? "Google button still visible in app (expected hidden)" : "Google button hidden in app";
});

const haveCreds = !!(EMAIL && PASSWORD);
let loggedIn = false;
if (!haveCreds) {
  for (const s of ["4 login with qa account", "5 open the 5 main screens", "6 send one chat message", "8 background and foreground keeps session"]) skip(s, "no A30_QA_EMAIL/A30_QA_PASSWORD secrets in this run");
} else {
  await step("4 login with qa account", async () => {
    await page.type("#auth-email", EMAIL);
    await page.type("#auth-password", PASSWORD);
    await page.evaluate(() => { const b = [...document.querySelectorAll("button")].find((x) => /^(sign in|دخول)$/i.test(x.innerText.trim())); b && b.click(); });
    await waitFor(() => !!document.querySelector("[data-testid=user-menu]"), null, 120000);
    loggedIn = true;
    await sleep(2500);
    shot("logged-in");
  });
  if (loggedIn) {
    await step("5 open the 5 main screens", async () => {
      const screens = [["dashboard", /^(dashboard|لوحة المعلومات)$/i], ["conversations", /^(conversations|المحادثات)$/i], ["tasks", /^(tasks & planner|tasks|المهام والتخطيط)$/i], ["memory", /^(long-term memory|الذاكرة طويلة الأمد)$/i], ["documents", /^(documents & search|المستندات والمعرفة)$/i]];
      const missing = [];
      for (const [n, re] of screens) {
        await openDrawer();
        if (!(await clickByText(re))) { missing.push(n); continue; }
        await sleep(3500);
        shot("screen-" + n);
      }
      if (missing.length) throw new Error("nav not found: " + missing.join(","));
    });
    await step("6 send one chat message", async () => {
      await openDrawer();
      if (!(await clickByText(/^(conversations|المحادثات)$/i))) throw new Error("no conversations nav");
      await sleep(2500);
      await clickByText(/new chat|محادثة جديدة/i);
      await sleep(1000);
      const msg = `android smoke ping ${Date.now()}`;
      await page.waitForSelector("textarea", { timeout: 30000 });
      await page.type("textarea", msg);
      await page.evaluate(() => { const b = [...document.querySelectorAll("button")].find((x) => /^(send|إرسال)$/i.test(x.innerText.trim())); b && b.click(); });
      await waitFor((m) => document.body.innerText.includes(m), msg, 30000);
      const before = (await text()).length;
      await waitFor((n) => document.body.innerText.length > n + 60, before, 90000);
      shot("chat-reply");
    });
  }
}

await step("7 rotate to landscape and back", async () => {
  adb("shell", "settings", "put", "system", "user_rotation", "1");
  await sleep(3000);
  const land = await page.evaluate(() => ({ w: innerWidth, h: innerHeight, over: document.scrollingElement.scrollWidth > innerWidth + 4 }));
  shot("landscape");
  adb("shell", "settings", "put", "system", "user_rotation", "0");
  await sleep(3000);
  const port = await page.evaluate(() => ({ w: innerWidth, h: innerHeight }));
  shot("portrait-again");
  if (!(land.w > land.h)) throw new Error(`landscape not applied ${land.w}x${land.h}`);
  if (!(port.h > port.w)) throw new Error(`portrait not restored ${port.w}x${port.h}`);
  return `landscape ${land.w}x${land.h} overflow=${land.over}; portrait ${port.w}x${port.h}`;
});

if (loggedIn) {
  await step("8 background and foreground keeps session", async () => {
    adb("shell", "input", "keyevent", "KEYCODE_HOME");
    await sleep(8000);
    adb("shell", "monkey", "-p", PKG, "-c", "android.intent.category.LAUNCHER", "1");
    await sleep(4000);
    try { await browser.disconnect(); } catch (e) { /* ignore */ }
    await connect(60000);
    await waitFor(() => !!document.querySelector("[data-testid=user-menu]"), null, 60000);
    shot("after-foreground");
  });
}

await step("9 offline banner and recovery (airplane mode)", async () => {
  adb("shell", "cmd", "connectivity", "airplane-mode", "enable");
  await sleep(6000);
  const off = await page.evaluate(() => ({ online: navigator.onLine, t: document.body.innerText }));
  shot("offline");
  const banner = /offline|غير متصل|no connection|لا يوجد اتصال/i.test(off.t);
  adb("shell", "cmd", "connectivity", "airplane-mode", "disable");
  await sleep(10000);
  const on = await page.evaluate(() => ({ online: navigator.onLine, t: document.body.innerText }));
  shot("back-online");
  if (off.online) throw new Error("navigator.onLine stayed true in airplane mode");
  if (!on.online) throw new Error("navigator.onLine did not recover");
  const cleared = !/offline|غير متصل/i.test(on.t);
  if (!banner) throw new Error("offline banner text not found while offline");
  if (!cleared) throw new Error("offline banner still shown after reconnect");
});

await step("10 no page errors, no crash in logcat", async () => {
  const log = adbq("logcat", "-d", "-v", "time");
  fs.writeFileSync(`${OUT}/logcat.txt`, log);
  const fatal = log.split("\n").filter((l) => /FATAL EXCEPTION|ANR in/.test(l) && l.includes(PKG)).slice(0, 3);
  fs.writeFileSync(`${OUT}/page-errors.txt`, consoleErrors.join("\n"));
  if (fatal.length) throw new Error("fatal in logcat: " + fatal[0].slice(0, 120));
  if (consoleErrors.length) throw new Error(`${consoleErrors.length} page errors: ${consoleErrors[0]}`);
});

fs.writeFileSync(`${OUT}/results.json`, JSON.stringify(results, null, 2));
const failed = results.filter((r) => r.status === "FAIL").length;
console.log(`SUMMARY pass=${results.filter((r) => r.status === "PASS").length} fail=${failed} skip=${results.filter((r) => r.status === "SKIP").length}`);
try { await browser?.disconnect(); } catch (e) { /* ignore */ }
process.exit(failed ? 1 : 0);
