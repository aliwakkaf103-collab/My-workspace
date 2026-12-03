// Offline indicator appears when the network drops and clears on reconnect.
import { launch, newContext, login, check, skip, shot, firstVisible, done } from "./lib.mjs";

const browser = await launch();
const { context } = await newContext(browser);
const page = await login(context);
await page.waitForLoadState("networkidle").catch(() => {});

await context.setOffline(true);
await page.waitForTimeout(1200);
const banner = await firstVisible(page, [
  page.getByText(/offline|no connection|غير متصل|لا يوجد اتصال/i),
  page.locator("[class*=offline], [aria-live]"),
], 5000);
check(!!banner, "offline indicator appeared when the network dropped");
await shot(page, "offline");

await context.setOffline(false);
await page.waitForTimeout(1500);
if (banner) {
  const cleared = await banner.waitFor({ state: "hidden", timeout: 6000 }).then(() => true).catch(() => false);
  check(cleared, "offline indicator cleared after reconnect");
} else {
  skip("nothing to clear (indicator never appeared)");
}
await browser.close();
done();
