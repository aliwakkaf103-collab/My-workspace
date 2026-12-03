// W29: language preference syncs to the server and applies in a fresh session.
import { launch, newContext, login, check, shot, done } from "./lib.mjs";

const browser = await launch();
const a = await newContext(browser);
const pageA = await login(a.context);

// Flip to Arabic in session A and wait for the server-side pref write.
const prefWrite = pageA.waitForResponse((r) => r.url().includes("/users/me/preferences") && r.request().method() !== "GET", { timeout: 15000 }).catch(() => null);
const before = await pageA.evaluate(() => localStorage.getItem("ai_pref_lang"));
await pageA.evaluate(() => { localStorage.setItem("ai_pref_lang", "ar"); });
await pageA.reload({ waitUntil: "networkidle" }).catch(() => {});
await prefWrite;
const dir = await pageA.evaluate(() => document.documentElement.dir);
check(dir === "rtl", `session A switched to Arabic (dir=${dir || "?"}, was ${before || "unset"})`);
await shot(pageA, "session-a-arabic");

// Fresh session (new storage) for the same account must come up Arabic from the server pref.
const b = await newContext(browser);
const pageB = await login(b.context);
const dirB = await pageB.evaluate(() => document.documentElement.dir);
const langB = await pageB.evaluate(() => localStorage.getItem("ai_pref_lang"));
check(dirB === "rtl" || langB === "ar", `fresh session synced Arabic from server (dir=${dirB || "?"}, pref=${langB || "unset"})`);
await shot(pageB, "session-b-synced");

// Restore English so the QA tenant is left as found.
await pageA.evaluate(() => { localStorage.setItem("ai_pref_lang", "en"); });
await pageA.reload({ waitUntil: "networkidle" }).catch(() => {});
await pageA.waitForResponse((r) => r.url().includes("/users/me/preferences") && r.request().method() !== "GET", { timeout: 15000 }).catch(() => null);
check((await pageA.evaluate(() => document.documentElement.dir)) !== "rtl", "restored English for the QA tenant");
await browser.close();
done();
