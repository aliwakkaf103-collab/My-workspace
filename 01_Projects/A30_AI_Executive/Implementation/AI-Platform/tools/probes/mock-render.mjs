// Rendered AR/EN, 390/1280 px pass with a MOCKED API. No credentials, no network to prod:
// every /api/v1 request is answered by Playwright. Run against a local build:
//   (cd apps/web && npx vite build --outDir /tmp/mockdist) ; (cd /tmp/mockdist && python3 -m http.server 4173 &)
//   QA_BASE_URL=http://127.0.0.1:4173 node tools/probes/mock-render.mjs [empty|error|offline]
// Checks per screen: horizontal overflow, page errors, html dir/lang, Latin words in Arabic text, screenshot.
import { launch, base, shot, done, check, fail } from "./lib.mjs";

const MODE = process.argv[2] || "empty";
const ME = { user: { id: "00000000-0000-4000-8000-000000000001", email: "mock@example.test", display_name: "Mock", access_tier: "super_admin" },
  memberships: [{ tenant_id: "00000000-0000-4000-8000-000000000002", tenant_name: "Mock", role: "owner" }], tenant: { id: "00000000-0000-4000-8000-000000000002", name: "Mock" } };
const env = (data, status = 200) => ({ status, contentType: "application/json", body: JSON.stringify(status >= 400 ? { error: { code: "INTERNAL", message: "x", details: {} } } : { data, meta: { request_id: "m", schema_version: "1.0" } }) });

const LONG_AR = "اجتماع مراجعة الميزانية السنوية مع فريق العمليات في دمشق وحلب واللاذقية والتحضير لتقرير الربع الرابع بالتفصيل";
const LONG_EN = "Quarterly budget review with the operations team across three regions and preparation of the fourth-quarter report in detail";
const LONG_TOKEN = "very-long-unbroken-identifier-" + "x".repeat(60) + "@example-company-domain.test";
function row(i, lang) {
  const text = i % 3 === 0 ? LONG_TOKEN : (lang === "ar" ? LONG_AR : LONG_EN);
  return { id: `00000000-0000-4000-8000-${String(1000 + i).padStart(12, "0")}`, name: text, title: text, subject: text, content: text + " " + text, summary: text, description: text, filename: `${text.slice(0, 40)}.pdf`,
    status: ["active", "pending", "done", "failed"][i % 4], kind: "note", type: "task", role: "member", key: `PRJ${i}`, email: LONG_TOKEN, action: "auth.login", action_type: ["soc.isolate_host", "task.execute", "deploy.promote"][i % 3], risk_level: ["high", "medium", "low"][i % 3], actor: LONG_TOKEN, detail: text, message: text, tags: ["tag-" + i, "وسم-طويل-جدا"],
    created_at: "2026-12-03T09:00:00Z", updated_at: "2026-12-04T09:00:00Z", is_pinned: i === 1, unread: i % 2 === 0, tool: "calendar.read", risk: "low", cost_usd: 0.123, amount: 1.5, result: text };
}
const browser = await launch();
for (const lang of ["ar", "en"]) for (const width of (process.env.WIDTHS || "390,1280").split(",").map(Number)) {
  const context = await browser.newContext({ viewport: { width, height: width < 600 ? 800 : 900 }, locale: lang === "ar" ? "ar" : "en-US" });
  await context.addInitScript(([l, t]) => { localStorage.setItem("ai_pref_lang", l); if (t) localStorage.setItem("ai_pref_theme", t); localStorage.setItem("a30_access_token", "mock"); localStorage.setItem("a30_refresh_token", "mock"); }, [lang, process.env.THEME || ""]);
  const errors = [];
  await context.route("**/api/v1/**", (route) => {
    const u = new URL(route.request().url()); const p = u.pathname.replace(/^.*\/api\/v1/, "");
    if (MODE === "error" && p !== "/auth/session-state") return route.fulfill(env({}, 500));
    if (p === "/auth/session-state") return route.fulfill(env({ authenticated: true }));
    if (p === "/me") return route.fulfill(env(ME));
    if (p.startsWith("/users/me/preferences")) return route.fulfill(env({ pref_lang: lang, pref_theme: null, persona_tone: null }));
    if (p === "/auth/refresh") return route.fulfill(env({ access_token: "mock" }));
    if (route.request().method() !== "GET") return route.fulfill(env({ ok: true }));
    if (p === "/onboarding") { const steps = [{ key: "chat", done: MODE === "full" }, { key: "memory", done: MODE === "full" }, { key: "document", done: false }, { key: "task", done: false }]; const d = steps.filter((x) => x.done).length; return route.fulfill(env({ steps, done: d, total: steps.length, complete: d === steps.length })); }
    if (MODE === "full") { const items = Array.from({ length: 12 }, (_, i) => row(i, lang)); return route.fulfill(env({ items, total: 12, daily: [], monthly: [], steps: [], findings: [], definitions: [], status: "ready", db: "ok", degraded: [] })); }
    return route.fulfill(env({ items: [], total: 0, daily: [], monthly: [], steps: [], findings: [], definitions: [], status: "ready", db: "ok", degraded: [] }));
  });
  const page = await context.newPage();
  page.on("pageerror", (e) => errors.push(String(e)));
  await page.goto(`${base()}/`, { waitUntil: "domcontentloaded" });
  await page.waitForTimeout(2500);
  if (MODE === "offline") { await context.setOffline(true); await page.waitForTimeout(800); }
  const tag = `${lang}-${width}-${MODE}`;
  const openMenu = async () => { if (width < 600) { await page.getByRole("button", { name: /^(menu|القائمة)/i }).first().click({ timeout: 3000 }).catch(() => {}); await page.waitForTimeout(400); } };
  await openMenu();
  // Tag the sidebar/drawer buttons: the smallest ancestor that holds 12+ buttons.
  const n = await page.evaluate(() => {
    const all = [...document.querySelectorAll("button")].filter((e) => e.offsetParent);
    let best = null;
    for (const b of all) { let el = b.parentElement; while (el && el !== document.body) { const c = [...el.querySelectorAll("button")].filter((x) => x.offsetParent); if (c.length >= 12 && c.length <= 40) { if (!best || c.length < best.length) best = c; break; } el = el.parentElement; } }
    (best || []).forEach((e, i) => e.setAttribute("data-qa-nav", String(i)));
    return (best || []).length;
  });
  const navBtns = page.locator("[data-qa-nav]");
  console.log(tag, "nav buttons", n);
  if (!n && MODE === "error") { const alert = await page.locator('[role="alert"]').first().isVisible().catch(() => false); check(alert, `${tag}: API 5xx at boot shows a visible alert with retry, not a silent login form`); await shot(page, `${tag}-boot`); await context.close(); continue; }
  if (!n) { fail(`${tag}: no sidebar buttons found`); await shot(page, `${tag}-noshell`); await context.close(); continue; }
  const labels = [];
  for (let i = 0; i < n; i++) labels.push((await navBtns.nth(i).innerText().catch(() => "")).trim() || (await navBtns.nth(i).getAttribute("aria-label").catch(() => "")) || "");
  for (let i = 0; i < n; i++) {
    if (width < 600 && !(await navBtns.nth(i).isVisible().catch(() => false))) await openMenu();
    const b = navBtns.nth(i);
    if (!(await b.isVisible().catch(() => false))) continue;
    await b.click({ timeout: 3000 }).catch(() => {});
    await page.waitForTimeout(700);
    const r = await page.evaluate(() => {
      const de = document.documentElement; const txt = document.body.innerText;
      const latin = (txt.match(/[A-Za-z][A-Za-z\-]{3,}/g) || []).filter((w) => !/^(A30|Mock|mock|example|test|Android|Gmail|Google|Chrome)$/i.test(w) && !/very-long|example-company|^x+$/.test(w));
      const vw = window.innerWidth; let out = 0; const ex = [];
      for (const el of document.querySelectorAll("main *, [role=main] *")) {
        const r = el.getBoundingClientRect(); if (!r.width || getComputedStyle(el).visibility === "hidden") continue;
        if (r.right > vw + 1 || r.left < -1) { let a = el.parentElement, scroll = false; while (a && a !== document.body) { const o = getComputedStyle(a).overflowX; if (o === "auto" || o === "scroll" || o === "hidden") { scroll = true; break; } a = a.parentElement; } if (!scroll) { out++; if (ex.length < 2) ex.push((el.className || el.tagName).toString().slice(0, 40)); } }
      }
      const lum = (c) => { const v = c.slice(0, 3).map((x) => { x /= 255; return x <= 0.03928 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4); }); return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]; };
      const parse = (s) => { const m = s.match(/[\d.]+/g); return m ? m.map(Number) : [0, 0, 0, 0]; };
      const bgOf = (el) => { let a = el; while (a) { if (getComputedStyle(a).backgroundImage !== "none") return null; const c = parse(getComputedStyle(a).backgroundColor); if (c.length >= 3 && (c[3] === undefined || c[3] > 0.9)) return c; a = a.parentElement; } return [255, 255, 255, 1]; };
      let lowc = 0; const lowEx = [];
      for (const el of document.querySelectorAll("main *")) {
        if (![...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim())) continue;
        const r = el.getBoundingClientRect(); if (!r.width || !r.height) continue;
        const cs = getComputedStyle(el); if (cs.visibility === "hidden" || el.closest("[disabled]") || el.disabled) continue;
        const fg = parse(cs.color), bg = bgOf(el); if (!bg) continue; // gradient/image background: not measurable here
        const a = fg[3] === undefined ? 1 : fg[3];
        const mix = fg.slice(0, 3).map((x, i) => x * a + bg[i] * (1 - a));
        const L1 = lum(mix), L2 = lum(bg); const ratio = (Math.max(L1, L2) + 0.05) / (Math.min(L1, L2) + 0.05);
        const px = parseFloat(cs.fontSize), big = px >= 24 || (px >= 18.66 && Number(cs.fontWeight) >= 700);
        if (ratio < (big ? 3 : 4.5)) { lowc++; if (lowEx.length < 3) lowEx.push(`${(el.className || el.tagName).toString().slice(0, 24)}:${ratio.toFixed(1)}`); }
      }
      // Flex containers that rely on gap (matters on Chrome < 84, where flex gap is ignored).
      let gapFlex = 0; const gapEx = [];
      for (const el of document.querySelectorAll("main *")) {
        const cs = getComputedStyle(el); if (!/flex/.test(cs.display)) continue;
        const kids = [...el.children].filter((k) => k.getBoundingClientRect().width > 0);
        if (kids.length < 2) continue;
        if ((cs.columnGap !== "normal" && cs.columnGap !== "0px") || (cs.rowGap !== "normal" && cs.rowGap !== "0px")) { gapFlex++; if (gapEx.length < 3) gapEx.push((el.className || el.tagName).toString().slice(0, 28)); }
      }
      return { gapFlex, gapEx, lowc, lowEx, out, ex, over: de.scrollWidth - de.clientWidth, dir: de.dir, lang: de.lang, latin: [...new Set(latin)].slice(0, 6) };
    });
    const label = labels[i].replace(/\s+/g, " ").slice(0, 28);
    const bad = r.over > 1 || r.out > 0 || (lang === "ar" && r.dir !== "rtl");
    console.log(`${bad ? "BAD " : "ok  "} ${tag} [${label}] gapflex=${r.gapFlex}${r.gapEx.length ? "(" + r.gapEx.join(",") + ")" : ""} contrast<AA=${r.lowc}${r.lowEx.length ? "(" + r.lowEx.join(",") + ")" : ""} overflow=${r.over} escaped=${r.out}${r.ex.length ? "(" + r.ex.join(",") + ")" : ""} dir=${r.dir} lang=${r.lang}${lang === "ar" && r.latin.length ? " latin=" + r.latin.join(",") : ""}`);
    if (bad) fail(`${tag} ${label}`);
    if (width === 390 || bad) await shot(page, `${tag}-${i}`);
  }
  if (errors.length) fail(`${tag}: page errors ${errors.slice(0, 2).join(" | ")}`);
  await context.close();
}
await browser.close();
done();
