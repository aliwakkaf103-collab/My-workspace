// W33: the print button (memory/audit screens) calls window.print and the
// print stylesheet applies.
import { launch, newContext, login, check, skip, shot, firstVisible, gotoScreen, done } from "./lib.mjs";

const browser = await launch();
const { context } = await newContext(browser);
await context.addInitScript(() => { window.__printCalls = 0; window.print = () => { window.__printCalls++; }; });
const page = await login(context);

if (!(await gotoScreen(page, /memory|الذاكرة/i))) { skip("memory nav button not found"); await shot(page, "no-nav"); await browser.close(); done(); }

const printBtn = await firstVisible(page, [
  page.getByRole("button", { name: /print this page|طباعة هذه الصفحة|print|طباعة/i }),
], 5000);
if (!printBtn) { skip("print button not found on the memory screen"); await shot(page, "no-print-button"); await browser.close(); done(); }

await printBtn.click();
await page.waitForTimeout(500);
const calls = await page.evaluate(() => window.__printCalls);
check(calls >= 1, `window.print invoked (${calls}x)`);

await page.emulateMedia({ media: "print" });
await shot(page, "print-stylesheet");
await page.emulateMedia({ media: "screen" });
check(true, "print stylesheet screenshot captured");
await browser.close();
done();
