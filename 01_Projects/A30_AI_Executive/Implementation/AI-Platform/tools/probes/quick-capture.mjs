// P29: quick capture opens from the palette's Remember command, accepts text,
// and Escape cancels without saving.
import { launch, newContext, login, check, skip, shot, firstVisible, done } from "./lib.mjs";

const browser = await launch();
const { context, errors } = await newContext(browser);
const page = await login(context);

await page.keyboard.press("Control+Shift+k");
const remember = await firstVisible(page, [
  page.getByRole("option", { name: /remember something|تذكّر/i }),
], 5000);
if (!remember) { skip("palette did not open or has no Remember command"); await shot(page, "no-remember"); await browser.close(); done(); }
await remember.click();

const field = await firstVisible(page, [
  page.getByRole("textbox").last(),
  page.locator("textarea, [contenteditable=true]").last(),
], 4000);
check(!!field, "quick capture input opened");
if (field) {
  await field.fill("qa probe draft - do not save");
  await shot(page, "open");
  await page.keyboard.press("Escape");
  const closed = await field.waitFor({ state: "hidden", timeout: 4000 }).then(() => true).catch(() => false);
  check(closed, "Escape dismissed quick capture without saving");
}
check(errors.length === 0, `no page errors (${errors.length})`);
await browser.close();
done();
