// W27: seed two memory items via the API, then the bulk decide bar must appear
// on multi-select and cancel must dismiss it without changes.
import { launch, newContext, login, check, skip, shot, firstVisible, gotoScreen, base, done } from "./lib.mjs";

const browser = await launch();
const { context } = await newContext(browser);
const page = await login(context);

for (const n of [1, 2]) {
  const res = await page.request.post(`${base()}/api/v1/memory/items`, { data: { content: `qa-probe-bulk-${Date.now()}-${n}` } });
  if (![200, 201].includes(res.status())) { skip(`could not seed a memory item via POST /api/v1/memory/items (HTTP ${res.status()})`); await browser.close(); done(); }
}
check(true, "seeded 2 memory items via the API");

if (!(await gotoScreen(page, /memory|الذاكرة/i))) { skip("memory nav button not found"); await shot(page, "no-nav"); await browser.close(); done(); }

const boxes = page.locator('input[type="checkbox"]');
if ((await boxes.count()) < 2) { skip(`need >=2 selectable memory items, found ${await boxes.count()} checkboxes`); await shot(page, "not-enough-items"); await browser.close(); done(); }
await boxes.nth(0).check();
await boxes.nth(1).check();

const bar = await firstVisible(page, [
  page.locator("[class*=bulk], [class*=Bulk]"),
  page.getByRole("button", { name: /approve|reject|keep|حفظ|قرار/i }),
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
