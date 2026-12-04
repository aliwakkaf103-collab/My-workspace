import { launch, newContext, login, check, shot, gotoScreen, done, base } from "./lib.mjs";
const browser = await launch(); const { context, errors } = await newContext(browser); const page = await login(context);
// W31 titles per route
const titles = {};
for (const [n, re] of [["dash", /^dashboard$/i], ["tasks", /tasks & planner|tasks/i], ["memory", /long-term memory/i], ["budgets", /budgets/i], ["audit", /audit logs/i]]) {
  const ok = await gotoScreen(page, re); await page.waitForTimeout(500); titles[n] = ok ? await page.title() : "NAV-FAIL";
}
console.log("W31 titles", JSON.stringify(titles)); check(new Set(Object.values(titles)).size > 2, "W31 document.title differs per route");
// W23 digits + W26 filter on Tasks
await gotoScreen(page, /tasks & planner|tasks/i); await page.waitForTimeout(800);
const txt = await page.locator("main").innerText(); const ar = (txt.match(/[٠-٩]/g) || []).length; check(ar === 0, `W23 no Arabic-Indic digits on tasks screen (${ar})`);
console.log("W23 sample", JSON.stringify(txt.match(/\d{4}-\d{2}-\d{2}[^\n]{0,20}|\d{1,2}:\d{2}[^\n]{0,10}/g)?.slice(0, 3)));
const url0 = page.url();
const sel = page.locator("main select").first();
if (await sel.count()) { const opts = await sel.locator("option").allInnerTexts(); await sel.selectOption({ index: Math.min(1, opts.length - 1) }); await page.waitForTimeout(600); }
console.log("W26 url before/after", url0, "|", page.url()); check(page.url() !== url0 && /status|filter|q=|\?/.test(page.url()), "W26 filter reflected in URL");
await shot(page, "w26-tasks");
// W32 404
await page.goto(base() + "/no-such-route-qa", { waitUntil: "load" }); await page.waitForTimeout(1200);
const t404 = (await page.locator("body").innerText()).slice(0, 160).replace(/\n/g, " | "); console.log("W32 404 text", t404); await shot(page, "w32-404");
// P32 status
await page.goto(base() + "/status", { waitUntil: "load" }); await page.waitForTimeout(1500);
console.log("P32 status", (await page.title()), "|", (await page.locator("body").innerText()).slice(0, 160).replace(/\n/g, " | ")); await shot(page, "p32-status");
// P31 ? overlay
await page.goto(base() + "/", { waitUntil: "load" }); await page.waitForTimeout(1500);
await page.keyboard.press("Shift+Slash"); await page.waitForTimeout(600);
const dlg = page.getByRole("dialog").first(); const vis = await dlg.isVisible().catch(() => false);
check(vis, "P31 ? opens shortcut overlay"); console.log("P31", vis ? (await dlg.innerText()).slice(0, 140).replace(/\n/g, " | ") : "none"); await shot(page, "p31-shortcuts");
check(errors.length === 0, `errors ${errors.length}`);
await browser.close(); done();
