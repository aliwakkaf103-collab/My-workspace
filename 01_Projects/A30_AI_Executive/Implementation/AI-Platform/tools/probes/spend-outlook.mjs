// M11 spend outlook table under the forecast card on Budgets & Usage (read-only).
import { launch, newContext, login, check, skip, shot, gotoScreen, switchLang, done } from "./lib.mjs";
const browser = await launch();
const { context, errors } = await newContext(browser);
const page = await login(context);
if (!(await gotoScreen(page, /budgets|الميزانيات/i))) { skip("budgets nav not found"); await browser.close(); done(); }
const sec = page.locator("section.outlook-card").first();
await sec.waitFor({ timeout: 25000 }).catch(() => {});
if (!(await sec.count())) { skip("no outlook table (tenant has no actual usage this month)"); await shot(page, "no-outlook"); await browser.close(); done(); }
check((await sec.locator("tbody tr").count()) >= 1, "outlook table has at least one provider/model row");
check(/\$\d+\.\d{2}/.test(await sec.innerText()), "rows show dollar amounts with Western digits");
await shot(page, "outlook-en");
await switchLang(page); await page.waitForTimeout(1500);
await page.locator("section.outlook-card").first().waitFor({ timeout: 15000 }).catch(() => {});
await gotoScreen(page, /budgets|الميزانيات/i);
const ar = page.locator("section.outlook-card").first();
await ar.waitFor({ timeout: 25000 }).catch(() => {});
check(/[\u0600-\u06FF]/.test(await ar.innerText().catch(() => "")), "outlook heading is Arabic in the AR UI");
await shot(page, "outlook-ar");
await switchLang(page); await page.waitForTimeout(1000);
check(errors.length === 0, `no page errors (${errors.length})`);
await browser.close(); done();
