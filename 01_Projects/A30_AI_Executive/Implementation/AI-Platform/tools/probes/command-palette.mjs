// P30: Ctrl+K opens the command palette, a query filters, Esc closes.
import { launch, newContext, login, check, skip, shot, firstVisible, done } from "./lib.mjs";

const browser = await launch();
const { context, errors } = await newContext(browser);
const page = await login(context);

await page.keyboard.press("Control+k");
const palette = await firstVisible(page, [
  page.getByRole("dialog"),
  page.getByRole("combobox"),
  page.locator("[class*=palette], [class*=command]"),
], 5000);
if (!palette) {
  await page.keyboard.press("Meta+k");
  await page.waitForTimeout(500);
}
check(!!palette, "command palette opened via Ctrl+K");
await shot(page, "palette");

if (palette) {
  await page.keyboard.type("settings");
  await page.waitForTimeout(600);
  const option = await firstVisible(page, [page.getByRole("option").first(), page.locator("[role=listbox] *").first()], 3000);
  check(!!option, "query returned at least one result");
  await shot(page, "query");
  await page.keyboard.press("Escape");
  const closed = await palette.waitFor({ state: "hidden", timeout: 4000 }).then(() => true).catch(() => false);
  check(closed, "Escape closed the palette");
}
check(errors.length === 0, `no page errors (${errors.length})`);
await browser.close();
done();
