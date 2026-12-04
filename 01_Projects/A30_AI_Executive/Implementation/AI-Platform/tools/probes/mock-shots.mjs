// Screenshots of chosen screens with the MOCKED API (full-mode rows), 390 px. Works with any Chromium, including a
// Chromium 83 binary: CHROME_PATH=/path/to/chrome node tools/probes/mock-shots.mjs <outdir> [lang] [screen indexes, comma]
import { launch, base } from "./lib.mjs";
import fs from "node:fs";
const out = process.argv[2] || "/tmp/shots"; const lang = process.argv[3] || "ar"; const idx = (process.argv[4] || "1,3,9,10").split(",").map(Number);
fs.mkdirSync(out, { recursive: true });
const LONG = lang === "ar" ? "اجتماع مراجعة الميزانية السنوية مع فريق العمليات" : "Quarterly budget review with the operations team";
const row = (i) => ({ id: `00000000-0000-4000-8000-${String(1000 + i).padStart(12, "0")}`, name: LONG, title: LONG, subject: LONG, content: LONG, summary: LONG, description: LONG, filename: "report-" + i + ".pdf", status: ["active", "pending", "done"][i % 3], kind: "note", role: "member", key: "PRJ" + i, action_type: ["soc.isolate_host", "task.execute", "deploy.promote"][i % 3], risk_level: ["high", "medium", "low"][i % 3], tags: ["tag"], created_at: "2026-12-03T09:00:00Z", updated_at: "2026-12-04T09:00:00Z" });
const ME = { user: { id: "00000000-0000-4000-8000-000000000001", email: "mock@example.test", display_name: "Mock", access_tier: "super_admin" }, memberships: [{ tenant_id: "t", role: "owner" }] };
const env = (data) => ({ status: 200, contentType: "application/json", body: JSON.stringify({ data, meta: {} }) });
const browser = await launch();
console.log("browser", browser.version());
const ctx = await browser.newContext({ viewport: { width: 390, height: 800 } });
await ctx.addInitScript(([l]) => { localStorage.setItem("ai_pref_lang", l); localStorage.setItem("a30_access_token", "mock"); localStorage.setItem("a30_refresh_token", "mock"); }, [lang]);
await ctx.route("**/api/v1/**", (route) => {
  const p = new URL(route.request().url()).pathname.replace(/^.*\/api\/v1/, "");
  if (p === "/auth/session-state") return route.fulfill(env({ authenticated: true }));
  if (p === "/me") return route.fulfill(env(ME));
  if (p.startsWith("/users/me/preferences")) return route.fulfill(env({ pref_lang: lang, pref_theme: null, persona_tone: null }));
  if (route.request().method() !== "GET") return route.fulfill(env({ ok: true }));
  if (p === "/onboarding") { const steps = [{ key: "chat", done: true }, { key: "memory", done: true }, { key: "document", done: false }, { key: "task", done: false }]; return route.fulfill(env({ steps, done: 2, total: 4, complete: false })); }
  return route.fulfill(env({ items: Array.from({ length: 6 }, (_, i) => row(i)), total: 6, steps: [], findings: [] }));
});
const page = await ctx.newPage();
page.on("pageerror", (e) => console.log("pageerror", String(e).slice(0, 160)));
await page.goto(`${base()}/`, { waitUntil: "domcontentloaded" });
await page.waitForTimeout(2500);
await page.screenshot({ path: `${out}/${lang}-chat.png` });
for (const i of idx) {
  await page.getByRole("button", { name: /^(menu|القائمة)/i }).first().click({ timeout: 4000 }).catch(() => {});
  await page.waitForTimeout(400);
  const ok = await page.evaluate((k) => {
    const all = [...document.querySelectorAll("button")].filter((e) => e.offsetParent);
    let best = null; for (const b of all) { let el = b.parentElement; while (el && el !== document.body) { const c = [...el.querySelectorAll("button")].filter((x) => x.offsetParent); if (c.length >= 12 && c.length <= 40) { if (!best || c.length < best.length) best = c; break; } el = el.parentElement; } }
    if (!best || !best[k]) return false; best[k].click(); return true;
  }, i);
  await page.waitForTimeout(900);
  await page.screenshot({ path: `${out}/${lang}-screen${i}.png` });
  console.log("screen", i, ok);
}
await browser.close();
