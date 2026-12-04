// Arabic RTL mobile audit: switch to Arabic, walk every Wave 6/7/8 screen at
// 390px, report horizontal overflow and clipped elements per screen with
// screenshots, then restore English. CSS fixes land in
// apps/web/src/styles/wave-ar-mobile.css based on this probe's output.
import { launch, newContext, login, check, skip, shot, gotoScreen, switchLang, done } from "./lib.mjs";

const SCREENS = [
  [/dashboard|لوحة المعلومات/i, "dashboard"],
  [/my space|مساحتي/i, "my-space"],
  [/projects|إدارة المشاريع/i, "projects"],
  [/^conversations$|المحادثات/i, "conversations"],
  [/chat history|سجل المحادثات/i, "chat-history"],
  [/tasks|المهام/i, "tasks"],
  [/agents|الوكلاء/i, "agents"],
  [/memory|الذاكرة/i, "memory"],
  [/documents|knowledge|المستندات/i, "knowledge"],
  [/tools|الأدوات والموافقات/i, "tools-approvals"],
  [/budgets|الميزانيات/i, "budgets"],
  [/audit|سجل التدقيق/i, "audit"],
  [/^(notifications|الإشعارات)$/i, "notifications"],
  [/devices|integrations|الأجهزة/i, "admin-devices"],
  [/account|إعدادات الحساب/i, "account"],
  [/preferences|language|اللغة والمظهر/i, "preferences"],
];

const browser = await launch();
const { context } = await newContext(browser, { viewport: { width: 390, height: 844 } });
const page = await login(context);

const startDir = await page.evaluate(() => document.documentElement.dir || "ltr");
if (!(await switchLang(page))) { skip("user-menu language control not found"); await shot(page, "no-lang-control"); await browser.close(); done(); }
await page.waitForTimeout(800);
const dir = await page.evaluate(() => document.documentElement.dir);
check(dir === "rtl", `UI switched to Arabic at 390px (dir=${dir || "?"})`);

// At 390px the sidebar is a drawer: open it with the hamburger before every
// nav click (selecting a screen closes it again).
async function openDrawer() {
  const open = await page.locator("aside .drawer-head .icon-btn").first().isVisible().catch(() => false);
  if (open) return;
  const burger = page.locator("header.topbar button.icon-btn.mobile-only").first();
  if (await burger.isVisible().catch(() => false)) {
    await burger.click();
    await page.waitForTimeout(400);
  }
}

for (const [re, name] of SCREENS) {
  await openDrawer();
  if (!(await gotoScreen(page, re))) { skip(`${name}: nav button not found`); continue; }
  await page.waitForTimeout(700);
  const res = await page.evaluate(() => {
    const vw = document.documentElement.clientWidth;
    const pageW = document.scrollingElement.scrollWidth;
    const clipped = [];
    for (const el of document.querySelectorAll("main *")) {
      const r = el.getBoundingClientRect();
      if (r.width > vw + 4 && r.height > 0 && clipped.length < 5) {
        clipped.push(`${el.tagName.toLowerCase()}.${String(el.className).split(" ")[0]} w=${Math.round(r.width)}`);
      }
    }
    return { pageW, vw, clipped };
  });
  check(res.pageW <= res.vw + 1, `${name}: no horizontal page overflow in Arabic (scrollWidth=${res.pageW} vs viewport=${res.vw})`);
  check(res.clipped.length === 0, `${name}: no clipped elements${res.clipped.length ? " (found " + res.clipped.join(", ") + ")" : ""}`);
  await shot(page, `ar-390-${name}`);
}

await switchLang(page);
await page.waitForTimeout(800);
check((await page.evaluate(() => document.documentElement.dir || "ltr")) === startDir, "restored the original language");
await browser.close();
done();
