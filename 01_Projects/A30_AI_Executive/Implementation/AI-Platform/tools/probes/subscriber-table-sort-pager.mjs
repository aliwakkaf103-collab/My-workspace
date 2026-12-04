// Subscriber table (My space): sort toggles on a column header, pager advances.
import { launch, newContext, login, check, skip, shot, firstVisible, gotoScreen, done } from "./lib.mjs";

const browser = await launch();
const { context } = await newContext(browser);
const page = await login(context);

if (!(await gotoScreen(page, /my space|مساحة|الأجهزة|devices/i))) { skip("NOT testable without admin: subscriber screen nav button not found"); await shot(page, "no-nav"); await browser.close(); done(); }

const table = await firstVisible(page, [page.locator("table")], 6000);
if (!table) { skip("NOT testable without admin: no table on the subscriber screen (needs a QA tenant with the subscriber panel populated)"); await shot(page, "no-table"); await browser.close(); done(); }
const rowCount = await table.locator("tbody tr").count();
if (rowCount < 2) { skip(`subscriber table has ${rowCount} row(s); seed >=2 agents/members in the QA tenant to test sort+pager`); await shot(page, "one-row"); await browser.close(); done(); }

const firstCell = () => table.locator("tbody tr td").first().textContent();
const headerBtn = await firstVisible(page, [
  table.locator("thead th button").first(),
  table.locator("thead th").first(),
]);
const before = (await firstCell())?.trim();
await headerBtn.click();
await page.waitForTimeout(600);
const mid = (await firstCell())?.trim();
const aria1 = await table.locator("thead [aria-sort]").first().getAttribute("aria-sort").catch(() => null);
await headerBtn.click();
await page.waitForTimeout(600);
const after = (await firstCell())?.trim();
check(before !== mid || mid !== after || !!aria1, `sort toggles (before="${before}" mid="${mid}" after="${after}" aria-sort=${aria1})`);
await shot(page, "sorted");

const nextBtn = await firstVisible(page, [
  page.getByRole("button", { name: /next|التالي/i }),
], 2000);
if (nextBtn && !(await nextBtn.isDisabled().catch(() => false))) {
  const top = (await firstCell())?.trim();
  await nextBtn.click();
  await page.waitForTimeout(600);
  check((await firstCell())?.trim() !== top, "pager advanced to a different first row");
  await shot(page, "page-2");
} else {
  skip("pager next button absent or disabled (single page of rows)");
}
await browser.close();
done();
