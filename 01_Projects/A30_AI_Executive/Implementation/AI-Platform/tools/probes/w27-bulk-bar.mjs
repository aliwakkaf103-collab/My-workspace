// W27: memory bulk decide bar. Uses the QA tenant's own memory items when at
// least two selectable rows exist; otherwise seeds two via the API and deletes
// them again at the end (cleanup is always attempted).
import { launch, newContext, login, check, skip, shot, firstVisible, gotoScreen, base, done } from "./lib.mjs";

const browser = await launch();
const { context } = await newContext(browser);
const page = await login(context);
const seededIds = [];

async function cleanup() {
  for (const id of seededIds) {
    const res = await page.request.delete(`${base()}/api/v1/memory/items/${id}`).catch(() => null);
    console.log(`${res && res.ok() ? "PASS" : "FAIL"} w27-bulk-bar: cleanup DELETE /memory/items/${id} -> ${res ? res.status() : "no response"}`);
  }
}

if (!(await gotoScreen(page, /memory|الذاكرة/i))) { skip("memory nav button not found"); await shot(page, "no-nav"); await browser.close(); done(); }

let boxes = page.locator('input[type="checkbox"]');
if ((await boxes.count()) >= 2) {
  check(true, `using ${await boxes.count()} existing memory items (no seeding needed)`);
} else {
  for (const n of [1, 2]) {
    const res = await page.request.post(`${base()}/api/v1/memory/items`, { data: { content: `qa-probe-bulk-${Date.now()}-${n}` } });
    if (![200, 201].includes(res.status())) { skip(`fewer than 2 memory items and seeding failed via POST /api/v1/memory/items (HTTP ${res.status()})`); await browser.close(); done(); }
    const body = await res.json().catch(() => ({}));
    const id = body?.data?.id || body?.data?.item?.id;
    if (id) seededIds.push(id);
  }
  check(seededIds.length === 2, "seeded 2 memory items via the API (will be deleted after)");
  await page.reload({ waitUntil: "networkidle" }).catch(() => {});
  await gotoScreen(page, /memory|الذاكرة/i);
  boxes = page.locator('input[type="checkbox"]');
  if ((await boxes.count()) < 2) { skip(`seeded items not visible as checkboxes on the memory list (found ${await boxes.count()})`); await shot(page, "seeded-not-visible"); await cleanup(); await browser.close(); done(); }
}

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

await cleanup();
await browser.close();
done();
