// W27: selecting memory items shows the bulk decide bar; cancel restores.
import { launch, newContext, login, check, skip, shot, firstVisible, done } from "./lib.mjs";

const browser = await launch();
const { context } = await newContext(browser);
const page = await login(context);
await page.goto(`${new URL(page.url()).origin}/memory`, { waitUntil: "networkidle" }).catch(() => {});

const boxes = page.locator('input[type="checkbox"]');
const n = await boxes.count();
if (n < 2) { skip(`need >=2 selectable memory items, found ${n}`); await shot(page, "not-enough-items"); await browser.close(); done(); }
await boxes.nth(0).check();
await boxes.nth(1).check();

const bar = await firstVisible(page, [
  page.getByRole("button", { name: /decide|keep|archive|حفظ/i }).first().locator("xpath=ancestor-or-self::*[self::div or self::section][1]"),
  page.locator("[class*=bulk], [class*=Bulk]"),
], 4000);
check(!!bar, "bulk decide bar appeared after selecting 2 items");
await shot(page, "bulk-bar");

const cancelBtn = await firstVisible(page, [page.getByRole("button", { name: /cancel|clear|إلغاء/i })], 2000);
if (cancelBtn) {
  await cancelBtn.click();
  check(!(await bar.isVisible().catch(() => false)), "cancel dismissed the bulk bar without changes");
} else {
  skip("no cancel control on the bulk bar");
}
await browser.close();
done();
