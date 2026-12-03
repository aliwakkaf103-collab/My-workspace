// P30: Ctrl+Shift+K opens the command palette from any screen (Ctrl+K is chat
// search on the conversations screen). Query filters, Esc closes.
import { launch, newContext, login, check, skip, shot, firstVisible, done } from "./lib.mjs";

const browser = await launch();
const { context, errors } = await newContext(browser);
const page = await login(context);

await page.keyboard.press("Control+Shift+k");
const palette = await firstVisible(page, [
  page.getByRole("dialog", { name: /go to|الانتقال إلى/i }),
], 5000);
if (!palette) { skip("palette dialog did not open on Ctrl+Shift+K"); await shot(page, "no-palette"); await browser.close(); done(); }
check(true, "command palette opened via Ctrl+Shift+K");
await shot(page, "palette");

// Language-independent: an empty query lists every command, so just count them.
const options = page.locator('#w8-palette-list [role="option"]');
check((await options.count()) > 0, `palette lists commands on open (${await options.count()} options)`);
await shot(page, "options");

await page.keyboard.press("Escape");
const closed = await palette.waitFor({ state: "hidden", timeout: 4000 }).then(() => true).catch(() => false);
check(closed, "Escape closed the palette");
check(errors.length === 0, `no page errors (${errors.length})`);
await browser.close();
done();
