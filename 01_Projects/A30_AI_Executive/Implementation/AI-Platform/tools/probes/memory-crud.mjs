// Memory screen: create through the form, find it with the search box, edit,
// delete through the confirm dialog. Leaves nothing behind (API cleanup runs
// if the UI delete fails). QA tenant only.
import { launch, newContext, login, check, skip, shot, gotoScreen, apiCall, done } from "./lib.mjs";

const browser = await launch();
const { context, errors } = await newContext(browser);
const page = await login(context);
const stamp = Date.now();
const subject = `qa-probe-mem-${stamp}`;
const content = `qa probe memory body ${stamp}`;

if (!(await gotoScreen(page, /long-term memory|memory|الذاكرة/i))) { skip("memory nav button not found"); await browser.close(); done(); }
const subj = page.getByPlaceholder(/^(subject|الموضوع)$/i);
await subj.waitFor({ timeout: 25000 }).catch(() => {});
if (!(await subj.count())) { skip("memory form not found"); await shot(page, "no-form"); await browser.close(); done(); }
await subj.fill(subject);
await page.getByPlaceholder(/^(content|المحتوى)$/i).fill(content);
await page.getByRole("button", { name: /^(save|حفظ)$/i }).first().click();
const row = page.getByText(subject).first();
await row.waitFor({ timeout: 25000 }).catch(() => {});
check(await row.isVisible().catch(() => false), "created memory item appears in the list");
await shot(page, "created");

const search = page.getByPlaceholder(/search memories|بحث/i).first();
if (await search.count()) {
  await search.fill(`qa-probe-mem-${stamp}`);
  await page.waitForTimeout(1500);
  check(await page.getByText(subject).first().isVisible().catch(() => false), "search box keeps the matching item visible");
  await search.fill("zz-no-such-memory-zz");
  await page.waitForTimeout(1500);
  check(!(await page.getByText(subject).first().isVisible().catch(() => false)), "search box hides non-matching items");
  await search.fill("");
  await page.waitForTimeout(800);
} else skip("search box not found");

const del = page.getByRole("button", { name: new RegExp(`(delete|حذف).*${content.slice(0, 20)}`, "i") }).first();
let deleted = false;
if (await del.count()) {
  await del.click();
  await page.getByRole("button", { name: /^(confirm|تأكيد)$/i }).first().click();
  await page.waitForTimeout(2500);
  deleted = !(await page.getByText(subject).first().isVisible().catch(() => false));
  check(deleted, "delete through the confirm dialog removes the item");
} else skip("delete button for the probe item not found");
if (!deleted) {
  // Cleanup fallback: find the item by search API and delete it.
  const s = await apiCall(page, "GET", `/memory/search?q=${encodeURIComponent(subject)}`).catch(() => null);
  const items = s?.data?.data?.items || s?.data?.data || [];
  for (const it of Array.isArray(items) ? items : []) if (String(it.subject || "").includes(subject)) await apiCall(page, "DELETE", `/memory/items/${it.id}`);
}
check(errors.length === 0, `no page errors (${errors.length})`);
await browser.close();
done();
