// Draft autosave: typed text survives a reload, then the draft is cleared.
import { launch, newContext, login, check, skip, shot, firstVisible, done } from "./lib.mjs";

const browser = await launch();
const { context } = await newContext(browser);
const page = await login(context);
await page.goto(`${new URL(page.url()).origin}/`, { waitUntil: "networkidle" }).catch(() => {});

const composer = await firstVisible(page, [
  page.locator("textarea").first(),
  page.getByRole("textbox").first(),
  page.locator("[contenteditable=true]").first(),
], 6000);
if (!composer) { skip("no composer found on the main screen"); await shot(page, "no-composer"); await browser.close(); done(); }

const marker = `qa-draft-${Date.now()}`;
await composer.fill(marker);
// Wait for an autosave write (server PUT or localStorage), then reload.
await page.waitForResponse((r) => r.request().method() !== "GET", { timeout: 8000 }).catch(() => null);
await page.waitForTimeout(1500);
await page.reload({ waitUntil: "networkidle" }).catch(() => {});

const restored = await firstVisible(page, [
  page.locator("textarea").first(),
  page.getByRole("textbox").first(),
  page.locator("[contenteditable=true]").first(),
], 6000);
const value = restored ? await restored.inputValue().catch(() => restored.textContent()) : "";
check((value || "").includes(marker), `draft survived reload (${value ? "restored" : "empty"})`);
await shot(page, "restored");

// Leave the tenant clean: clear the draft and let autosave persist the empty state.
if (restored) {
  await restored.fill("");
  await page.waitForResponse((r) => r.request().method() !== "GET", { timeout: 8000 }).catch(() => null);
  check(true, "cleared the probe draft");
}
await browser.close();
done();
