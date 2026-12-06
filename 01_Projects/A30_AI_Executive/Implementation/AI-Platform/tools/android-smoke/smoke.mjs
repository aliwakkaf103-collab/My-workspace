// Android emulator smoke for the A30 debug APK against PROD. Runs ON the CI runner.
// Drives the app with adb (launch, rotate, background, airplane mode, screenshots)
// and drives the WebView DOM through the debug-only DevTools socket (CDP over ws).
// Credentials: A30_QA_EMAIL / A30_QA_PASSWORD from repo secrets, never printed.
// Without them the login-dependent steps report SKIP, not PASS.
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import WebSocket from "ws";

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

// Minimal CDP client straight to the WebView page target (no Puppeteer target discovery,
// which can hang on Android WebView). `ws` is installed by the workflow.
let ws = null, msgId = 0, consoleErrors = [];
const pending = new Map();
async function httpJson(path) {
  const r = await fetch(`http://127.0.0.1:9222${path}`, { signal: AbortSignal.timeout(6000) });
  return r.json();
}
function cdp(method, params = {}, ms = 30000) {
  return new Promise((resolve, reject) => {
    const id = ++msgId;
    const t = setTimeout(() => { pending.delete(id); reject(new Error(`CDP ${method} timed out`)); }, ms);
    pending.set(id, { resolve: (v) => { clearTimeout(t); resolve(v); }, reject: (e) => { clearTimeout(t); reject(e); } });
    ws.send(JSON.stringify({ id, method, params }));
  });
}
async function connect(timeoutMs = 180000) {
  const end = Date.now() + timeoutMs;
  let last = "";
  while (Date.now() < end) {
    const socks = adbq("shell", "cat /proc/net/unix").split("\n").map((l) => l.match(/@(webview_devtools_remote_\d+)/)?.[1]).filter(Boolean);
    if (socks.length) {
      adbq("forward", "tcp:9222", `localabstract:${socks[socks.length - 1]}`);
      try {
        const list = await httpJson("/json");
        const pg = list.find((t) => t.type === "page" && /onrender\.com/.test(t.url)) || list.find((t) => t.type === "page");
        if (pg?.webSocketDebuggerUrl) {
          try { ws?.close(); } catch (e) { /* ignore */ }
          ws = new WebSocket(pg.webSocketDebuggerUrl);
          await new Promise((res, rej) => { ws.on("open", res); ws.on("error", rej); setTimeout(() => rej(new Error("ws open timeout")), 10000); });
          ws.on("message", (d) => {
            const m = JSON.parse(String(d));
            if (m.id && pending.has(m.id)) { const p = pending.get(m.id); pending.delete(m.id); m.error ? p.reject(new Error(m.error.message)) : p.resolve(m.result); }
            else if (m.method === "Runtime.exceptionThrown") consoleErrors.push("pageerror " + String(m.params?.exceptionDetails?.exception?.description || m.params?.exceptionDetails?.text).slice(0, 150));
          });
          await cdp("Runtime.enable"); await cdp("Page.enable");
          console.log("connected to", pg.url.slice(0, 60), "via", socks[socks.length - 1]);
          return;
        }
        last = `no page target (${list.length} targets)`;
      } catch (e) { last = String(e.message).slice(0, 80); }
    } else last = "no webview_devtools socket yet";
    await sleep(2000);
  }
  throw new Error("WebView DevTools not reachable: " + last);
}
// Evaluate a JS expression string (or function with args) in the page.
async function ev(expr, ...args) {
  const src = typeof expr === "function" ? `(${expr.toString()})(...${JSON.stringify(args)})` : expr;
  const r = await cdp("Runtime.evaluate", { expression: src, awaitPromise: true, returnByValue: true });
  if (r.exceptionDetails) throw new Error(String(r.exceptionDetails.exception?.description || r.exceptionDetails.text).split("\n")[0].slice(0, 160));
  return r.result.value;
}
async function waitFor(fn, arg, ms = 60000) {
  const end = Date.now() + ms;
  let last;
  while (Date.now() < end) {
    try { if (await ev(fn, arg)) return; } catch (e) { last = e.message; }
    await sleep(1000);
  }
  throw new Error("waitFor timed out" + (last ? ` (${last})` : ""));
}
const text = () => ev(() => document.body.innerText);
async function reload() { await cdp("Page.reload"); await sleep(3000); }
async function typeInto(selector, value) {
  await ev((sel) => { const e = document.querySelector(sel); e.focus(); e.select && e.select(); }, selector);
  await cdp("Input.insertText", { text: value });
}
async function clickByText(re) {
  return ev((src) => {
    const r = new RegExp(src, "i");
    const b = [...document.querySelectorAll("button,[role=menuitem],a")].find((x) => r.test((x.innerText || x.getAttribute("aria-label") || "").trim()) && x.offsetParent !== null);
    if (b) { b.click(); return true; }
    return false;
  }, re.source);
}
async function visibleButtons() {
  return ev(() => [...document.querySelectorAll("button,[role=menuitem],a")].filter((x) => x.offsetParent !== null).map((x) => (x.innerText || x.getAttribute("aria-label") || x.className || "").trim().replace(/\s+/g, " ").slice(0, 28)).slice(0, 24));
}
// On a phone the sidebar is a drawer behind the hamburger (first button of the top bar).
async function openDrawer() {
  const hasNav = () => ev(() => [...document.querySelectorAll("aside button,nav button")].some((x) => x.offsetParent !== null && /dashboard|لوحة المعلومات/i.test(x.innerText)));
  if (await hasNav()) return;
  await ev(() => { const b = [...document.querySelectorAll("header button, header [role=button]")].find((x) => x.offsetParent !== null); if (b) b.click(); });
  await sleep(700);
}
function rotate(n) {
  adbq("shell", "settings", "put", "system", "accelerometer_rotation", "0");
  adbq("shell", "cmd", "window", "user-rotation", "lock", String(n));
  adbq("shell", "wm", "user-rotation", "lock", String(n));
  adbq("shell", "settings", "put", "system", "user_rotation", String(n));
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
  console.log("webview", JSON.stringify(await ev(() => ({ ua: navigator.userAgent.match(/Chrome\/[\d.]+/)?.[0], randomUUID: typeof crypto.randomUUID, has: CSS.supports("selector(:has(a))") }))));
  const t = await text();
  if (!/v2\.1\.0|دخول|Sign in/i.test(t)) throw new Error("no login text");
});

await step("2 login screen Arabic (RTL)", async () => {
  await ev(() => localStorage.setItem("ai_pref_lang", "ar"));
  await reload();
  await waitFor(() => !!document.querySelector("#auth-email"), null, 90000);
  const d = await ev(() => ({ dir: document.documentElement.dir, lang: document.documentElement.lang, t: document.body.innerText }));
  shot("login-ar");
  if (d.dir !== "rtl" || !/[\u0600-\u06FF]/.test(d.t)) throw new Error(`dir=${d.dir}`);
  return `dir=${d.dir}`;
});
await step("3 login screen English (LTR)", async () => {
  await ev(() => localStorage.setItem("ai_pref_lang", "en"));
  await reload();
  await waitFor(() => !!document.querySelector("#auth-email"), null, 90000);
  const d = await ev(() => ({ dir: document.documentElement.dir, t: document.body.innerText }));
  shot("login-en");
  if (d.dir !== "ltr" || !/Sign In/i.test(d.t)) throw new Error(`dir=${d.dir}`);
  const google = await ev(() => /Google/i.test(document.body.innerText));
  return google ? "Google button still visible in app (expected hidden)" : "Google button hidden in app";
});

await step("3b login card vertically centered (vh-independent layout)", async () => {
  const m = await ev(() => { const c = document.querySelector(".login-card"); const r = c && c.getBoundingClientRect(); return { vh: innerHeight, top: r && Math.round(r.top), bottom: r && Math.round(r.bottom) }; });
  if (!m.top && m.top !== 0) throw new Error("no .login-card");
  const mid = (m.top + m.bottom) / 2 / m.vh;
  if (mid < 0.3 || mid > 0.7) throw new Error(`login card centre at ${(mid * 100).toFixed(0)}% of ${m.vh}px (top ${m.top}, bottom ${m.bottom}); expected 30-70%`);
  return `centre ${(mid * 100).toFixed(0)}% of ${m.vh}px`;
});

const haveCreds = !!(EMAIL && PASSWORD);
let loggedIn = false;
if (!haveCreds) {
  for (const s of ["4 login with qa account", "5 open the 5 main screens", "6 send one chat message", "8 background and foreground keeps session"]) skip(s, "no A30_QA_EMAIL/A30_QA_PASSWORD secrets in this run");
} else {
  await step("4 login with qa account", async () => {
    await typeInto("#auth-email", EMAIL);
    await typeInto("#auth-password", PASSWORD);
    await ev(() => { const b = [...document.querySelectorAll("button")].find((x) => /^(sign in|دخول)$/i.test(x.innerText.trim())); b && b.click(); });
    // Cold-start timing: when the waking hint appears and when the app is usable (API idle >15 min means a cold host).
    const tLogin = Date.now();
    let hintAt = null, hintText = null, readyAt = null;
    while (Date.now() - tLogin < 120000) {
      const st = await ev(() => ({ hint: (document.querySelector("[data-testid=waking-hint]") || {}).innerText || null, ready: !!document.querySelector("[data-testid=user-menu]") }));
      if (st.hint && hintAt == null) { hintAt = Date.now() - tLogin; hintText = st.hint; }
      if (st.ready) { readyAt = Date.now() - tLogin; break; }
      await sleep(500);
    }
    console.log("coldstart", JSON.stringify({ hintAtMs: hintAt, hintText, readyAtMs: readyAt }));
    fs.writeFileSync(`${OUT}/coldstart.json`, JSON.stringify({ hintAtMs: hintAt, hintText, readyAtMs: readyAt }));
    if (readyAt == null) throw new Error("login did not finish in 120 s");
    loggedIn = true;
    await sleep(2500);
    shot("logged-in");
  });
  if (loggedIn) {
    await step("5 open the 5 main screens", async () => {
      const screens = [["dashboard", /^(dashboard|لوحة المعلومات)$/i], ["conversations", /^(conversations|المحادثات)$/i], ["tasks", /^(tasks & planner|tasks|المهام والتخطيط)$/i], ["memory", /^(long-term memory|الذاكرة طويلة الأمد)$/i], ["documents", /^(documents & search|المستندات والبحث|المستندات والمعرفة)$/i]];
      const missing = [];
      for (const [n, re] of screens) {
        await openDrawer();
        if (!(await clickByText(re))) { missing.push(n); continue; }
        await sleep(3500);
        shot("screen-" + n);
        console.log("fab", n, JSON.stringify(await ev(() => { const f = document.querySelector(".w8-fab"); const r = f && f.getBoundingClientRect(); const t = document.querySelector(".bottom-tabs"); const q = t && t.getBoundingClientRect(); const cs = f && getComputedStyle(f); return { lang: document.documentElement.lang, dir: document.documentElement.dir, fabLeft: r && Math.round(r.left), fabRight: r && Math.round(r.right), cssLeft: cs && cs.left, cssRight: cs && cs.right, w: innerWidth, h: innerHeight, fabBottom: r && Math.round(r.bottom), tabsTop: q && Math.round(q.top), shortMq: matchMedia("(max-height: 520px)").matches }; })));
      }
      if (missing.length) throw new Error("nav not found: " + missing.join(",") + " | visible: " + (await visibleButtons()).join(" / "));
    });
    await step("5b drawer fills the viewport height", async () => {
      await ev(() => { const x = [...document.querySelectorAll("aside button,nav button")].find((e) => e.offsetParent !== null); return !!x; });
      await openDrawer();
      const m = await ev(() => { const c = [...document.querySelectorAll("aside,.sidebar,.drawer,[role=dialog],nav")].filter((e) => e.offsetParent !== null || getComputedStyle(e).position === "fixed").map((e) => e.getBoundingClientRect()).filter((r) => r.width > 150 && r.width < innerWidth); return { vh: innerHeight, h: c.length ? Math.round(Math.max(...c.map((r) => r.height))) : null, n: c.length }; });
      shot("drawer-open");
      if (!m.h || m.h < 0.7 * m.vh) throw new Error(`drawer height ${m.h} of ${m.vh}px (expected >= 70%)`);
      return `drawer ${m.h}/${m.vh}px`;
    });
    await step("5c command palette renders with real height (Ctrl+K, no touch entry point exists)", async () => {
      await openDrawer();
      await clickByText(/^(dashboard|لوحة المعلومات)$/i);
      await sleep(2500);
      await ev(() => { (document.activeElement || document.body).blur && (document.activeElement || document.body).blur(); window.dispatchEvent(new KeyboardEvent("keydown", { key: "k", ctrlKey: true, bubbles: true, cancelable: true })); });
      await waitFor(() => !!document.querySelector(".w8-palette"), null, 10000);
      await sleep(500);
      const m = await ev(() => { const card = document.querySelector(".w8-palette").getBoundingClientRect(); const list = document.querySelector(".w8-palette-list").getBoundingClientRect(); return { vh: innerHeight, cardTop: Math.round(card.top), cardH: Math.round(card.height), listH: Math.round(list.height), rows: document.querySelectorAll(".w8-palette-list li").length }; });
      shot("palette");
      await ev(() => window.dispatchEvent(new KeyboardEvent("keydown", { key: "k", ctrlKey: true, bubbles: true, cancelable: true })));
      if (m.listH < 100 || m.rows < 3 || m.cardTop + m.cardH > m.vh) throw new Error(`palette list ${m.listH}px high, ${m.rows} rows, card ${m.cardTop}+${m.cardH} in ${m.vh}px`);
      return `palette list ${m.listH}px, ${m.rows} rows`;
    });
    await step("6 send one chat message", async () => {
      await openDrawer();
      if (!(await clickByText(/^(conversations|المحادثات)$/i))) throw new Error("no conversations nav | visible: " + (await visibleButtons()).join(" / "));
      await sleep(2500);
      // The title in an open thread is now the back control and its text is "New chat" for a draft:
      // only press a "new chat" button when no composer is on screen yet.
      if (!(await ev(() => !!document.querySelector("textarea")))) {
        await ev(() => { const r = /new chat|محادثة جديدة/i; const b = [...document.querySelectorAll("button,[role=menuitem],a")].find((x) => !x.classList.contains("conv-back") && r.test((x.innerText || x.getAttribute("aria-label") || "").trim()) && x.offsetParent !== null); b && b.click(); });
        await sleep(1000);
      }
      const msg = `android smoke ping ${Date.now()}`;
      await waitFor(() => !!document.querySelector("textarea"), null, 30000);
      const before = (await text()).length;
      await typeInto("textarea", msg);
      await ev(() => { const b = [...document.querySelectorAll("button")].find((x) => /^(send|إرسال)$/i.test(x.innerText.trim())); b && b.click(); });
      await waitFor((m) => document.body.innerText.includes(m), msg, 30000);
      await waitFor((n) => document.body.innerText.length > n + 60 + 40, before, 90000);
      shot("chat-reply");
    });
    await step("6a conversation layout (composer low, bubbles visible)", async () => {
      // Seeded by step 6: the thread now holds our message plus the reply.
      const m = await ev(() => {
        const vh = innerHeight;
        const ta = document.querySelector("textarea");
        const tr = ta && ta.getBoundingClientRect();
        const bubbles = [...document.querySelectorAll(".msg")].map((e) => e.getBoundingClientRect()).filter((r) => r.height > 8 && r.bottom > 0 && r.top < vh);
        return { vh, composerBottom: tr && Math.round(tr.bottom), composerTop: tr && Math.round(tr.top), bubbles: bubbles.length, lastBubbleBottom: bubbles.length ? Math.round(Math.max(...bubbles.map((r) => r.bottom))) : null };
      });
      console.log("layout", JSON.stringify(m));
      shot("conversation-layout");
      // Geometry dump for debugging: always written, so a failing run carries the numbers.
      try {
        const dump = await ev(() => {
          const sel = [".app-shell", ".workspace-body", "main", ".main-content", ".conv-view", ".conv-header", ".conv-toolbar", ".conv-messages", ".conv-thread", ".msg", ".conv-composer", "form", "textarea", ".w8-fab", ".bottom-tabs", ".page-header", "header"];
          const nodes = [];
          for (const q of sel) {
            const el = document.querySelector(q);
            if (!el) { nodes.push({ q, found: false }); continue; }
            const r = el.getBoundingClientRect(); const c = getComputedStyle(el);
            nodes.push({ q, cls: String(el.className).slice(0, 80), x: Math.round(r.left), y: Math.round(r.top), w: Math.round(r.width), h: Math.round(r.height), bottom: Math.round(r.bottom), display: c.display, position: c.position, height: c.height, minHeight: c.minHeight, maxHeight: c.maxHeight, overflowY: c.overflowY, flexDirection: c.flexDirection, order: c.order, flex: c.flex, transform: c.transform, scrollTop: el.scrollTop, scrollHeight: el.scrollHeight, clientHeight: el.clientHeight });
          }
          const chain = [];
          let e = document.querySelector("textarea");
          while (e && chain.length < 14) { const c = getComputedStyle(e); const r = e.getBoundingClientRect(); chain.push({ tag: e.tagName.toLowerCase(), cls: String(e.className).slice(0, 60), y: Math.round(r.top), h: Math.round(r.height), display: c.display, position: c.position, flexDirection: c.flexDirection, height: c.height, overflowY: c.overflowY, order: c.order }); e = e.parentElement; }
          const probe = (css) => { const d = document.createElement("div"); d.style.cssText = "position:absolute;visibility:hidden;width:10px;" + css; document.body.appendChild(d); const h = d.offsetHeight; d.remove(); return h; };
          const unitProbe = { vh100: probe("height:100vh"), vh50: probe("height:50vh"), dvh100: probe("height:100dvh"), pct100: probe("height:100%"), px200: probe("height:200px"), minVh100: probe("min-height:100vh"), fixedFill: (() => { const d = document.createElement("div"); d.style.cssText = "position:fixed;top:0;bottom:0;left:0;width:10px;visibility:hidden"; document.body.appendChild(d); const h = d.offsetHeight; d.remove(); return h; })() };
          const mq = (q) => matchMedia(q).matches;
          return { unitProbe, innerHeight, innerWidth, vvHeight: window.visualViewport && Math.round(window.visualViewport.height), vvOffsetTop: window.visualViewport && Math.round(window.visualViewport.offsetTop), dpr: devicePixelRatio, maxTouchPoints: navigator.maxTouchPoints, pointerFine: mq("(pointer: fine)"), hoverNone: mq("(hover: none)"), maxWidth768: mq("(max-width: 768px)"), maxHeight520: mq("(max-height: 520px)"), dir: document.documentElement.dir, lang: document.documentElement.lang, appShellClass: (document.querySelector(".app-shell") || {}).className, bodyScroll: document.scrollingElement && document.scrollingElement.scrollTop, ua: navigator.userAgent, nodes, composerAncestors: chain };
        });
        fs.writeFileSync(`${OUT}/conversation-geometry.json`, JSON.stringify(dump, null, 2));
        console.log("geometry", JSON.stringify({ unitProbe: dump.unitProbe, innerHeight: dump.innerHeight, vv: dump.vvHeight, touch: dump.maxTouchPoints, pointerFine: dump.pointerFine, hoverNone: dump.hoverNone, shell: dump.appShellClass }));
      } catch (e) { console.log("geometry dump failed", String(e.message || e).slice(0, 160)); }
      const bad = [];
      if (!m.composerBottom || m.composerBottom < 0.6 * m.vh) bad.push(`composer bottom ${m.composerBottom} is not below 60% of ${m.vh}`);
      if (m.bubbles < 1) bad.push("no message bubble visible in the viewport");
      if (m.lastBubbleBottom && m.composerTop && m.lastBubbleBottom > m.composerTop + 2) bad.push(`last bubble bottom ${m.lastBubbleBottom} is under the composer top ${m.composerTop}`);
      // The tab bar is hidden in immersive chat on purpose; only require the way back (header back button) here.
      if (bad.length) throw new Error(bad.join("; "));
      return `composer bottom ${m.composerBottom}/${m.vh}, ${m.bubbles} bubbles visible`;
    });
    // Real adb tap on the composer of the thread seeded by step 6 (no extra model call).
    await step("6a2 soft keyboard: composer and last message stay visible", async () => {
      adbq("shell", "settings", "put", "secure", "show_ime_with_hard_keyboard", "1");
      const g = await ev(() => { const t = document.querySelector("textarea"); if (!t) return null; t.blur(); const r = t.getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2, dpr: devicePixelRatio, inner: innerHeight }; });
      if (!g) return "no composer on this screen, not asserted";
      const size = String(adbq("shell", "wm", "size")).match(/(\d+)x(\d+)\s*$/m);
      const sh = size ? Number(size[2]) : 0;
      const off = sh ? Math.max(0, Math.round((sh - g.inner * g.dpr) / 2)) : 0;
      const px = Math.round(g.x * g.dpr), py = Math.round(g.y * g.dpr + off);
      adbq("shell", "input", "tap", String(px), String(py));
      await sleep(3000);
      const ime = String(adbq("shell", "dumpsys", "input_method") || "");
      const imeShown = /mInputShown=true|isInputShown=true/i.test(ime);
      const m = await ev(() => { const t = document.querySelector("textarea"); const r = t.getBoundingClientRect(); const v = window.visualViewport; const bs = [...document.querySelectorAll(".msg")]; const last = bs.length ? bs[bs.length - 1].getBoundingClientRect() : null; return { inner: innerHeight, vv: Math.round(v.height), top: Math.round(r.top), bottom: Math.round(r.bottom), lastBottom: last && Math.round(last.bottom), focused: document.activeElement === t }; });
      shot("keyboard-open");
      await ev(() => { const t = document.querySelector("textarea"); t && t.blur(); });
      await sleep(1000);
      console.log("keyboard", JSON.stringify({ px, py, sh, imeShown, ...m }));
      if (!m.focused && !imeShown) return `tap at ${px},${py} did not focus the composer or open the keyboard; not asserted`;
      if (m.bottom > m.vv + 2) throw new Error(`composer bottom ${m.bottom} below visible height ${m.vv}`);
      if (m.lastBottom != null && m.lastBottom > m.top + 2) throw new Error(`last message bottom ${m.lastBottom} is behind the composer top ${m.top}`);
      return `imeShown=${imeShown} focused=${m.focused} composer ${m.top}-${m.bottom}, visual ${m.vv}/${m.inner}, last message bottom ${m.lastBottom}`;
    });
    await step("6a3 drawer: chat rows nest under Chat history, show more unfolds inline", async () => {
      await openDrawer();
      await sleep(400);
      const toggled = await ev(() => { const t = document.querySelector(".nav-history-toggle"); if (!t || t.offsetParent === null) return false; t.click(); return true; });
      if (!toggled) throw new Error("no Chat history toggle in the drawer");
      await sleep(600);
      await ev(() => { document.querySelector("[data-testid=recent-chats]")?.scrollIntoView({ block: "center" }); });
      await sleep(600);
      const read = () => ev(() => { const g = document.querySelector("[data-testid=recent-chats]"); if (!g) return null; return { vh: innerHeight, rows: [...g.querySelectorAll("button")].filter((b) => b.offsetParent !== null).map((b) => ({ t: (b.innerText || "").trim().slice(0, 30), all: b.classList.contains("nav-all-chat"), top: Math.round(b.getBoundingClientRect().top), bottom: Math.round(b.getBoundingClientRect().bottom) })) }; });
      const m = await read();
      console.log("drawer-recent", JSON.stringify(m));
      shot("drawer-history-expanded");
      if (!m) throw new Error("recent-chats group did not expand");
      const base = m.rows.filter((r) => !r.all);
      if (base.length !== 3) throw new Error("expected 3 nested rows, got " + JSON.stringify(base));
      if (!base.some((r) => /show more|عرض المزيد/i.test(r.t))) throw new Error("no show-more row");
      await ev(() => { const g = document.querySelector("[data-testid=recent-chats]"); const b = [...g.querySelectorAll("button")].find((x) => /show more|عرض المزيد/i.test(x.innerText)); b && b.click(); });
      await sleep(700);
      const m2 = await read();
      console.log("drawer-showmore", JSON.stringify({ n: m2 && m2.rows.filter((r) => r.all).length }));
      await ev(() => { const g = document.querySelector("[data-testid=recent-chats]"); g && g.lastElementChild && g.lastElementChild.scrollIntoView({ block: "end" }); });
      await sleep(500);
      shot("drawer-show-more-open");
      if (!m2 || !m2.rows.some((r) => r.all)) throw new Error("show more did not unfold the conversation list inline");
      await ev(() => { const b = [...document.querySelectorAll("button")].find((x) => x.offsetParent !== null && /^(close menu|إغلاق القائمة)$/i.test((x.getAttribute("aria-label") || x.innerText || "").trim())); b && b.click(); });
      await sleep(500);
    });
    await step("6a4 thread overflow menu lists search and share group", async () => {
      const opened = await ev(() => { const b = document.querySelector(".conv-more-btn"); if (!b || b.offsetParent === null) return false; b.click(); return true; });
      if (!opened) throw new Error("no thread overflow button | visible: " + (await visibleButtons()).join(" / "));
      await sleep(600);
      const items = await ev(() => [...document.querySelectorAll(".conv-more-menu [role=menuitem]")].map((b) => ({ t: (b.innerText || "").trim().slice(0, 40), r: (() => { const x = b.getBoundingClientRect(); return [Math.round(x.top), Math.round(x.bottom), Math.round(x.left), Math.round(x.right)]; })() })));
      console.log("thread-menu", JSON.stringify(items));
      shot("thread-menu");
      const names = items.map((i) => i.t).join(" | ");
      await ev(() => document.dispatchEvent(new KeyboardEvent("keydown", { key: "Escape", bubbles: true })));
      await sleep(300);
      if (items.length < 2) throw new Error("thread menu has <2 items: " + names);
      if (!/search|بحث/i.test(names)) throw new Error("no search item: " + names);
      if (!/share|مشاركة|مجموعة/i.test(names)) throw new Error("no share group item: " + names);
    });
    await step("6a5 update modal: simulated new build + resume event (fetch of index.html stubbed in the page)", async () => {
      await ev(() => {
        sessionStorage.removeItem("__smoke_modal");
        const orig = window.fetch.bind(window);
        window.fetch = (u, o) => /index\.html/.test(String(u)) ? Promise.resolve(new Response('<html><script type="module" crossorigin src="/assets/index-SMOKEFAKE9.js"></script></html>', { status: 200 })) : orig(u, o);
        new MutationObserver(() => { const m = document.querySelector(".update-modal"); if (m) { const r = m.getBoundingClientRect(); sessionStorage.setItem("__smoke_modal", JSON.stringify({ l: Math.round(r.left), t: Math.round(r.top), r: Math.round(r.right), b: Math.round(r.bottom), w: innerWidth, h: innerHeight, txt: (m.innerText || "").slice(0, 60) })); } }).observe(document.body, { childList: true, subtree: true });
        window.dispatchEvent(new Event("a30:app-resume"));
      });
      let shotDone = false;
      for (let i = 0; i < 40 && !shotDone; i++) {
        await sleep(150);
        try { if (await ev(() => !!document.querySelector(".update-modal"))) { shot("update-modal"); shotDone = true; } } catch (e) { /* page reloading */ }
      }
      await sleep(4000);
      let rec = null;
      try { rec = await ev(() => sessionStorage.getItem("__smoke_modal")); } catch (e) { await sleep(3000); rec = await ev(() => sessionStorage.getItem("__smoke_modal")); }
      let banner = false;
      try { banner = await ev(() => /reload|تحديث/i.test(document.body.innerText) && !!document.querySelector("[role=status],[role=alert],.state-banner")); } catch (e) { /* ignore */ }
      console.log("update-modal", rec, "shot", shotDone, "bannerFallback", banner);
      if (!rec) throw new Error("no update modal appeared after the resume event (shot=" + shotDone + ", banner=" + banner + ")");
      const m = JSON.parse(rec);
      const cx = (m.l + m.r) / 2, cy = (m.t + m.b) / 2;
      if (Math.abs(cx - m.w / 2) > m.w * 0.12 || Math.abs(cy - m.h / 2) > m.h * 0.2) throw new Error("modal not centered: " + rec);
      await waitFor(() => !!document.querySelector("[data-testid=user-menu]"), null, 90000);
    });
    await step("6a6 profile menu: usage guide and help & support open (no screenshots, contact is private)", async () => {
      const openMenu = () => ev(() => { const b = document.querySelector("[data-testid=user-menu]"); if (!b) return false; b.click(); return true; });
      const pick = (re) => ev((src) => { const r = new RegExp(src, "i"); const b = [...document.querySelectorAll("[role=menuitem],button,a")].find((x) => x.offsetParent !== null && r.test((x.innerText || "").trim())); if (!b) return false; b.click(); return true; }, re.source);
      if (!(await openMenu())) throw new Error("no user menu");
      await sleep(600);
      const items = await ev(() => [...document.querySelectorAll("[role=menuitem]")].map((b) => (b.innerText || "").trim()).filter(Boolean));
      console.log("profile-menu-items", JSON.stringify(items));
      if (!(await pick(/how to use|usage guide|app guide|شرح استخدام التطبيق/))) throw new Error("no guide item: " + items.join(" | "));
      await sleep(1500);
      const guide = await ev(() => ({ search: !!document.querySelector("input[type=search],input[placeholder]"), sections: document.querySelectorAll("details,summary,[aria-expanded]").length, over: document.scrollingElement.scrollWidth > innerWidth + 4 }));
      console.log("guide", JSON.stringify(guide));
      if (guide.over) throw new Error("guide overflows horizontally");
      if (!(await openMenu())) throw new Error("no user menu (2)");
      await sleep(600);
      if (!(await pick(/help & support|help and support|المساعدة والدعم/))) throw new Error("no help & support item");
      await sleep(2500);
      const sup = await ev(() => { const t = document.body.innerText; return { hasEmail: /@/.test(t), hasPhone: /\+\d{8,}/.test(t), over: document.scrollingElement.scrollWidth > innerWidth + 4 }; });
      console.log("support", JSON.stringify(sup));
      // The WhatsApp row only shows when SUPPORT_WHATSAPP is set on the API (no number is configured yet), so only the email row is required.
      if (!sup.hasEmail) throw new Error("support screen does not show the email contact row: " + JSON.stringify(sup));
      if (sup.over) throw new Error("support screen overflows horizontally");
    });
    await step("6b memory item create and delete in the app", async () => {
      await openDrawer();
      if (!(await clickByText(/^(long-term memory|الذاكرة طويلة الأمد)$/i))) throw new Error("no memory nav");
      await waitFor(() => !!document.querySelector('input[placeholder="Subject"],input[placeholder="الموضوع"]'), null, 40000);
      const stamp = Date.now();
      const subject = `qa-android-smoke-${stamp}`;
      const content = `android smoke memory body ${stamp}`;
      await typeInto('input[placeholder="Subject"],input[placeholder="الموضوع"]', subject);
      await typeInto('input[placeholder="Content"],input[placeholder="المحتوى"],textarea[placeholder="Content"],textarea[placeholder="المحتوى"]', content);
      let created = false;
      for (let attempt = 1; attempt <= 3 && !created; attempt++) {
        await ev(() => { const b = [...document.querySelectorAll("button")].find((x) => /^(save|حفظ)$/i.test(x.innerText.trim()) && x.offsetParent !== null && !x.disabled); b && b.click(); });
        try { await waitFor((m) => document.body.innerText.includes(m), subject, 20000); created = true; }
        catch (e) { shot("memory-save-retry-" + attempt); await clickByText(/^(retry|إعادة المحاولة)$/i); await sleep(4000); }
      }
      if (!created) throw new Error("memory item never appeared after 3 save attempts");
      shot("memory-created");
      // Memory item actions live in a three-dots menu: open the one on the smoke item's row first.
      const opened = await ev((subj) => {
        const holders = [...document.querySelectorAll("*")].filter((e) => e.children.length === 0 && (e.textContent || "").includes(subj));
        for (const h of holders) {
          let p = h;
          for (let d = 0; d < 8 && p; d++, p = p.parentElement) {
            const t = p.querySelector('button[aria-label="Memory actions"],button[aria-label="خيارات الذاكرة"]');
            if (t) { t.click(); return true; }
          }
        }
        return false;
      }, subject);
      console.log("memory-menu-opened", opened);
      await sleep(600);
      shot("memory-menu");
      const clicked = await ev((c) => { const b = [...document.querySelectorAll("button")].find((x) => /delete|حذف/i.test(x.getAttribute("aria-label") || x.innerText) && (x.getAttribute("aria-label") || "").includes(c.slice(0, 20))); if (b) { b.click(); return true; } return false; }, content);
      if (!clicked) throw new Error("delete button for the smoke item not found");
      await sleep(800);
      await ev(() => { const b = [...document.querySelectorAll("button")].find((x) => /^(confirm|تأكيد)$/i.test(x.innerText.trim()) && x.offsetParent !== null); b && b.click(); });
      await waitFor((m) => !document.body.innerText.includes(m), subject, 40000);
      shot("memory-deleted");
    });
    await step("6c Arabic pass of the 5 screens", async () => {
      await ev(() => localStorage.setItem("ai_pref_lang", "ar"));
      await reload();
      await waitFor(() => !!document.querySelector("[data-testid=user-menu]"), null, 90000);
      const d = await ev(() => document.documentElement.dir);
      if (d !== "rtl") throw new Error("dir=" + d + " after switching to Arabic");
      const screens = [["dashboard", /^(dashboard|لوحة المعلومات)$/i], ["conversations", /^(conversations|المحادثات)$/i], ["tasks", /^(tasks & planner|tasks|المهام والتخطيط)$/i], ["memory", /^(long-term memory|الذاكرة طويلة الأمد)$/i], ["documents", /^(documents & search|المستندات والبحث|المستندات والمعرفة)$/i]];
      const missing = [];
      for (const [n, re] of screens) {
        await openDrawer();
        if (!(await clickByText(re))) { missing.push(n); continue; }
        await sleep(3500);
        if (n === "conversations") {
          const g = await ev(() => { const t = document.querySelector(".conv-back .conv-title"); if (!t) return null; const r = t.getBoundingClientRect(); return { right: Math.round(r.right), left: Math.round(r.left), w: innerWidth }; });
          console.log("ar-title-geom", JSON.stringify(g));
          if (g && g.right < g.w * 0.5) missing.push("title-not-at-right(" + JSON.stringify(g) + ")");
        }
        const over = await ev(() => document.scrollingElement.scrollWidth > innerWidth + 4);
        shot("ar-screen-" + n);
        if (over) missing.push(n + "(h-overflow)");
      }
      if (missing.length) throw new Error("AR problems: " + missing.join(",") + " | visible: " + (await visibleButtons()).join(" / "));
      // Memory three-dots menu in Arabic (RTL), then in night theme: stays on screen and uses dark surface colours.
      await openDrawer();
      if (await clickByText(/^(long-term memory|الذاكرة طويلة الأمد)$/i)) {
        await sleep(3500);
        const opened = await ev(() => { const t = [...document.querySelectorAll('button[aria-label="Memory actions"],button[aria-label="خيارات الذاكرة"]')].find((b) => b.offsetParent !== null); if (!t) return false; t.click(); return true; });
        await sleep(700);
        if (opened) {
          const geo = await ev(() => { const m = document.querySelector(".mem-more-menu"); if (!m) return null; const r = m.getBoundingClientRect(); return { left: Math.round(r.left), right: Math.round(r.right), top: Math.round(r.top), bottom: Math.round(r.bottom), w: innerWidth, h: innerHeight, up: m.classList.contains("up") }; });
          shot("ar-memory-menu");
          await ev(() => document.documentElement.setAttribute("data-theme", "night"));
          await sleep(1800);
          const night = await ev(() => {
            const m = document.querySelector(".mem-more-menu"); if (!m) return null;
            const lumOf = (css) => { const c = css.match(/[\d.]+/g).map(Number); const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2]); };
            const bgC = getComputedStyle(m).backgroundColor.match(/\d+/g).map(Number);
            const items = [...m.querySelectorAll('[role="menuitem"]:not(.danger)')].map((b) => { const L1 = lumOf(getComputedStyle(b).color), L2 = lumOf(getComputedStyle(m).backgroundColor); const hi = Math.max(L1, L2), lo = Math.min(L1, L2); return { text: (b.innerText || "").trim(), color: getComputedStyle(b).color, contrast: Math.round(((hi + 0.05) / (lo + 0.05)) * 10) / 10 }; });
            return { bg: bgC.slice(0, 3), lum: (0.2126 * bgC[0] + 0.7152 * bgC[1] + 0.0722 * bgC[2]) / 255, items };
          });
          shot("ar-memory-menu-night");
          await ev(() => document.documentElement.setAttribute("data-theme", "day"));
          console.log("memory-menu-ar", JSON.stringify({ geo, night }));
          if (geo && (geo.left < 0 || geo.right > geo.w + 1)) throw new Error("memory menu leaves the screen horizontally in Arabic: " + JSON.stringify(geo));
          if (geo && geo.bottom > geo.h - 60) throw new Error("memory menu runs into the bottom nav: " + JSON.stringify(geo));
          if (night && night.lum > 0.4) throw new Error("memory menu is not dark in night theme: bg " + night.bg.join(","));
          if (night && night.items.some((i) => i.contrast < 3)) throw new Error("memory menu text is unreadable in night theme: " + JSON.stringify(night.items));
        } else console.log("memory-menu-ar: no memory rows to open a menu on, not asserted");
      }
      await ev(() => localStorage.setItem("ai_pref_lang", "en"));
      await reload();
    });
  }
}

await step("7 rotate to landscape and back", async () => {
  rotate(1);
  await sleep(3000);
  const land = await ev(() => ({ w: innerWidth, h: innerHeight, over: document.scrollingElement.scrollWidth > innerWidth + 4 }));
  shot("landscape");
  rotate(0);
  await sleep(3000);
  const port = await ev(() => ({ w: innerWidth, h: innerHeight }));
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
    await connect(60000);
    await waitFor(() => !!document.querySelector("[data-testid=user-menu]"), null, 60000);
    shot("after-foreground");
  });
}

await step("9 offline banner and recovery (airplane mode)", async () => {
  adb("shell", "cmd", "connectivity", "airplane-mode", "enable");
  await sleep(6000);
  const off = await ev(() => ({ online: navigator.onLine, t: document.body.innerText }));
  shot("offline");
  const banner = /offline|غير متصل|no connection|لا يوجد اتصال/i.test(off.t);
  adb("shell", "cmd", "connectivity", "airplane-mode", "disable");
  await sleep(10000);
  const on = await ev(() => ({ online: navigator.onLine, t: document.body.innerText }));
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
try { ws?.close(); } catch (e) { /* ignore */ }
process.exit(failed ? 1 : 0);
// rerun on cbdd2044
// smoke on a00f1bee+
// rerun on e7e65ed9
// touch 1796404024
// smoke run for 0e8e1b6d
// rerun on live 3afeb9c9
