// WCAG 2.0/2.1 A+AA sweep with axe-core (MPL-2.0, run locally, never shipped).
// Set AXE_PATH to node_modules/axe-core/axe.min.js (npm i axe-core in any temp dir).
import fs from "fs";
import { launch, newContext, login, check, skip, gotoScreen, switchLang, done } from "./lib.mjs";
const axePath = process.env.AXE_PATH || "/tmp/lh/node_modules/axe-core/axe.min.js";
if (!fs.existsSync(axePath)) { skip(`axe-core not found at ${axePath}`); done(); }
const axeSrc = fs.readFileSync(axePath, "utf8");
const browser = await launch();
const { context } = await newContext(browser);
const page = await login(context);
const screens = [["dashboard", /dashboard|لوحة المعلومات/i], ["my-space", /my space|مساحتي/i], ["projects", /^projects$|إدارة المشاريع/i], ["conversations", /^conversations$|^المحادثات$/i], ["tasks", /tasks|المهام/i], ["agents", /specialized agents|الوكلاء/i], ["memory", /long-term memory|الذاكرة/i], ["documents", /documents|المستندات/i], ["approvals", /tools & approvals|الأدوات والموافقات/i], ["budgets", /budgets|الميزانيات/i], ["notifications", /^notifications$|^الإشعارات$/i]];
// AXE_LANG=ar switches the UI to Arabic first (and restores English at the end).
let switched = false;
if (process.env.AXE_LANG === "ar") {
  const dir = await page.evaluate(() => document.documentElement.dir || "ltr");
  if (dir !== "rtl") { switched = await switchLang(page); await page.waitForTimeout(1500); }
}
if (process.env.AXE_LANG === "ar") check((await page.evaluate(() => document.documentElement.dir)) === "rtl", "UI is Arabic (rtl) for the scan");
for (const [name, re] of screens) {
  if (!(await gotoScreen(page, re))) { skip(`${name}: nav not found`); continue; }
  await page.waitForTimeout(2500);
  await page.evaluate(axeSrc);
  const r = await page.evaluate(async () => await axe.run(document, { runOnly: ["wcag2a", "wcag2aa", "wcag21aa"] }));
  for (const v of r.violations) console.log(`  ${v.impact} ${v.id} x${v.nodes.length} ${v.nodes[0].target.join(" ")} | ${v.help}`);
  check(r.violations.length === 0, `${name}: ${r.violations.length} axe violations`);
}
if (switched) { await switchLang(page); await page.waitForTimeout(1000); }
await browser.close();
done();
