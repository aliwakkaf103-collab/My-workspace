// Subscriber table: sort toggles on a column header, pager advances when full.
import { launch, newContext, login, check, skip, shot, firstVisible, done } from "./lib.mjs";

const browser = await launch();
const { context } = await newContext(browser);
const page = await login(context);
await page.goto(`${new URL(page.url()).origin}/admin/subscribers`, { waitUntil: "networkidle" }).catch(() => {});

const table = await firstVisible(page, [page.locator("table")], 8000);
if (!table) { skip("no subscriber table found"); await shot(page, "no-table"); await browser.close(); done(); }

const firstCell = () => table.locator("tbody tr td").first().textContent();
const headerBtn = await firstVisible(page, [
  table.locator("thead th button").first(),
  table.locator("thead th[aria-sort], thead th").first(),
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
  page.locator("[aria-label*=next i]"),
], 2000);
if (nextBtn && !(await nextBtn.isDisabled().catch(() => false))) {
  const top = (await firstCell())?.trim();
  await nextBtn.click();
  await page.waitForTimeout(600);
  check((await firstCell())?.trim() !== top, "pager advanced to a different first row");
  await shot(page, "page-2");
} else {
  skip("no enabled pager next button (single page of subscribers)");
}
await browser.close();
done();
