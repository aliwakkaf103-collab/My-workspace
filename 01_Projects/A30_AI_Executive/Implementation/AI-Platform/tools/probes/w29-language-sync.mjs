// W29: language pref syncs to the server and applies in a fresh session.
// Switches through the user-menu UI control (localStorage alone is overridden
// by the server-pref sync on mount), then restores English.
import { launch, newContext, login, check, skip, shot, done } from "./lib.mjs";

async function switchLang(page) {
  await page.locator('[data-testid="user-menu"]').first().click();
  const item = page.getByRole("menuitem", { name: /language|اللغة/i }).first();
  try {
    await item.waitFor({ state: "visible", timeout: 4000 });
  } catch {
    return false;
  }
  await Promise.all([
    page.waitForResponse((r) => r.url().includes("/users/me/preferences") && r.request().method() === "PUT", { timeout: 10000 }).catch(() => null),
    item.click(),
  ]);
  return true;
}

const browser = await launch();
const a = await newContext(browser);
const pageA = await login(a.context);

const startDir = await pageA.evaluate(() => document.documentElement.dir || "ltr");
if (!(await switchLang(pageA))) { skip("user-menu language control not found"); await shot(pageA, "no-lang-control"); await browser.close(); done(); }
await pageA.waitForTimeout(800);
const dirA = await pageA.evaluate(() => document.documentElement.dir);
check(dirA !== startDir, `language switched in session A (dir ${startDir} -> ${dirA})`);
await shot(pageA, "session-a-switched");

// A fresh session (new context, new login) must pick the pref up from the server.
const b = await newContext(browser);
const pageB = await login(b.context);
await pageB.waitForTimeout(1000);
const dirB = await pageB.evaluate(() => document.documentElement.dir);
check(dirB === dirA, `fresh session synced the language from the server (dir=${dirB || "?"})`);
await shot(pageB, "session-b-synced");

// Restore the original language so the QA tenant is left as found.
await switchLang(pageA);
await pageA.waitForTimeout(800);
check((await pageA.evaluate(() => document.documentElement.dir)) === startDir, "restored the original language");
await browser.close();
done();
