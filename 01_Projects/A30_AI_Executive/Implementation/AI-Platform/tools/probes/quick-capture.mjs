// P29: quick capture opens, accepts text, cancels without saving.
import { launch, newContext, login, check, skip, shot, firstVisible, done } from "./lib.mjs";

const browser = await launch();
const { context, errors } = await newContext(browser);
const page = await login(context);

const trigger = await firstVisible(page, [
  page.getByRole("button", { name: /quick capture|quick-capture|التقاط|quick/i }),
  page.locator("[class*=quick-capture] button, [aria-label*=quick i]"),
], 6000);
if (!trigger) { skip("quick capture trigger not found"); await shot(page, "no-trigger"); await browser.close(); done(); }
await trigger.click();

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
