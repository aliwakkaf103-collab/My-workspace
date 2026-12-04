// Reports where the floating Remember button sits relative to the bottom tabs / composer at phone sizes.
import { launch, newContext, login, check, gotoScreen, done } from "./lib.mjs";
const browser = await launch();
const { context } = await newContext(browser, { viewport: { width: 393, height: 751 } });
const page = await login(context);
await page.setViewportSize({ width: 393, height: 751 });
await page.waitForTimeout(1500);
const rect = (sel) => page.evaluate((s) => { const e = document.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect(); return { top: Math.round(r.top), bottom: Math.round(r.bottom), left: Math.round(r.left), right: Math.round(r.right), h: innerHeight }; }, sel);
await gotoScreen(page, /dashboard|home|الرئيسية|لوحة/i);
await page.waitForTimeout(1500);
const fab = await rect(".w8-fab"), tabs = await rect(".bottom-tabs, nav.bottom-tabs, [class*=bottom-tab]");
console.log("home fab", JSON.stringify(fab), "tabs", JSON.stringify(tabs));
check(fab && tabs && fab.bottom <= tabs.top, "Remember button sits above the bottom tabs on the home screen");
await gotoScreen(page, /conversations|المحادثات/i);
await page.waitForTimeout(1500);
console.log("conv fab", JSON.stringify(await rect(".w8-fab")), "tabs", JSON.stringify(await rect(".bottom-tabs")));
await browser.close(); done();
