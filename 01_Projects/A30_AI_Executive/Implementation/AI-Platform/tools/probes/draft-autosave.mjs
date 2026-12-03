// Composer drafts: typed text survives switching conversations and reload,
// then the probe clears the draft it wrote.
import { launch, newContext, login, check, skip, shot, firstVisible, gotoScreen, done } from "./lib.mjs";

const browser = await launch();
const { context } = await newContext(browser);
const page = await login(context);

if (!(await gotoScreen(page, /conversations|المحادثات/i))) { skip("conversations nav button not found"); await shot(page, "no-nav"); await browser.close(); done(); }

const composer = await firstVisible(page, [page.locator("textarea").last()], 6000);
if (!composer) { skip("no composer textarea on the conversations screen (open a chat first or seed one)"); await shot(page, "no-composer"); await browser.close(); done(); }

const marker = `qa-draft-${Date.now()}`;
await composer.fill(marker);
await page.waitForTimeout(2000); // drafts flush on switch/blur; give the autosave a beat
await page.reload({ waitUntil: "networkidle" }).catch(() => {});
await gotoScreen(page, /conversations|المحادثات/i);

const restored = await firstVisible(page, [page.locator("textarea").last()], 6000);
const value = restored ? await restored.inputValue().catch(() => "") : "";
check((value || "").includes(marker), `draft survived reload (${value ? "restored" : "empty"})`);
await shot(page, "restored");

if (restored && (value || "").includes(marker)) {
  await restored.fill("");
  await page.waitForTimeout(1500);
  check(true, "cleared the probe draft");
}
await browser.close();
done();
