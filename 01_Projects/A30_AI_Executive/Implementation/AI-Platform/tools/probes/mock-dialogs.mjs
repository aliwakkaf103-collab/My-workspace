// Dialog/drawer behaviour with a MOCKED API (no credentials, no prod). AR and EN, 390 px.
// Checks: role=dialog + aria-modal, focus moves inside, Tab stays inside, Escape closes, focus returns to the opener, RTL edge.
import { launch, base, shot, done, check } from "./lib.mjs";
const ME = { user: { id: "00000000-0000-4000-8000-000000000001", email: "mock@example.test", display_name: "Mock", access_tier: "super_admin" }, memberships: [{ tenant_id: "t", role: "owner" }] };
const env = (data) => ({ status: 200, contentType: "application/json", body: JSON.stringify({ data, meta: {} }) });
const browser = await launch();
for (const lang of ["ar", "en"]) {
  const context = await browser.newContext({ viewport: { width: 390, height: 800 } });
  await context.addInitScript(([l]) => { localStorage.setItem("ai_pref_lang", l); localStorage.setItem("a30_access_token", "mock"); localStorage.setItem("a30_refresh_token", "mock"); }, [lang]);
  await context.route("**/api/v1/**", (route) => {
    const p = new URL(route.request().url()).pathname.replace(/^.*\/api\/v1/, "");
    if (p === "/auth/session-state") return route.fulfill(env({ authenticated: true }));
    if (p === "/me") return route.fulfill(env(ME));
    if (p.startsWith("/users/me/preferences")) return route.fulfill(env({ pref_lang: lang, pref_theme: null, persona_tone: null }));
    return route.fulfill(env({ items: [] }));
  });
  const page = await context.newPage();
  await page.goto(`${base()}/`, { waitUntil: "domcontentloaded" });
  await page.waitForTimeout(2500);
  const rtl = lang === "ar";
  const inside = () => page.evaluate(() => { const d = document.querySelector('[role="dialog"]'); return !!d && d.contains(document.activeElement); });

  async function overlay(name, openFn, openerLocator) {
    await openFn(); await page.waitForTimeout(500);
    const dlg = page.locator('[role="dialog"]').first();
    const present = await dlg.isVisible().catch(() => false);
    check(present, `${lang} ${name}: dialog visible`);
    if (!present) return;
    check((await dlg.getAttribute("aria-modal")) === "true", `${lang} ${name}: aria-modal=true`);
    check(await inside(), `${lang} ${name}: focus starts inside`);
    let stayed = true; for (let i = 0; i < 25; i++) { await page.keyboard.press("Tab"); if (!(await inside())) { stayed = false; break; } }
    check(stayed, `${lang} ${name}: 25 Tab presses stay inside`);
    const box = await dlg.boundingBox();
    if (name === "drawer" && box) check(rtl ? box.x + box.width >= 389 : box.x <= 1, `${lang} drawer opens from the ${rtl ? "right" : "left"} edge (x=${Math.round(box.x)}, w=${Math.round(box.width)})`);
    await shot(page, `${lang}-${name}`);
    await page.keyboard.press("Escape"); await page.waitForTimeout(400);
    check(!(await dlg.isVisible().catch(() => false)), `${lang} ${name}: Escape closes`);
    if (openerLocator) check(await page.evaluate((sel) => document.activeElement === document.querySelector(sel) || !!document.activeElement?.closest(sel), openerLocator).catch(() => false), `${lang} ${name}: focus returns to the opener`);
  }

  await page.evaluate(() => { document.querySelector("button")?.setAttribute("data-qa-first", "1"); });
  await page.getByRole("button", { name: /^(menu|القائمة)/i }).first().evaluate((e) => e.setAttribute("data-qa-opener", "1")).catch(() => {});
  await overlay("drawer", async () => { await page.getByRole("button", { name: /^(menu|القائمة)/i }).first().click(); }, '[data-qa-opener="1"]');
  await overlay("palette", async () => { await page.keyboard.press("Control+k"); });
  await overlay("shortcuts", async () => { await page.getByRole("button", { name: /keyboard shortcuts|اختصارات/i }).first().click(); });
  // The user menu is a menu, not a modal dialog: role=menu, Escape closes, focus goes back to the trigger.
  const trig = page.locator('[data-testid="user-menu"]').first();
  await trig.click(); await page.waitForTimeout(400);
  const menu = page.locator('[role="menu"]').first();
  check(await menu.isVisible().catch(() => false), `${lang} user-menu: role=menu visible`);
  await shot(page, `${lang}-user-menu`);
  await page.keyboard.press("Escape"); await page.waitForTimeout(400);
  check(!(await menu.isVisible().catch(() => false)), `${lang} user-menu: Escape closes`);
  check(await trig.evaluate((e) => e === document.activeElement), `${lang} user-menu: focus returns to the trigger`);
  await context.close();
}
await browser.close();
done();
