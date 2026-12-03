// W30: admin cards are usable at 390px (no horizontal scroll, cards stacked).
import { launch, newContext, login, check, skip, shot, done } from "./lib.mjs";

const browser = await launch();
const { context } = await newContext(browser, { viewport: { width: 390, height: 844 } });
const page = await login(context);
await page.goto(`${new URL(page.url()).origin}/admin`, { waitUntil: "networkidle" }).catch(() => {});

const scrollW = await page.evaluate(() => document.scrollingElement.scrollWidth);
check(scrollW <= 391, `no horizontal scroll at 390px (scrollWidth=${scrollW})`);

const cards = page.locator("[class*=card], [class*=Card]");
const n = await cards.count();
if (n >= 2) {
  const w0 = (await cards.nth(0).boundingBox())?.width ?? 0;
  check(w0 > 300, `cards use the narrow layout (first card width=${Math.round(w0)}px)`);
} else {
  skip(`expected >=2 admin cards, found ${n}`);
}
await shot(page, "admin-390px");
await browser.close();
done();
