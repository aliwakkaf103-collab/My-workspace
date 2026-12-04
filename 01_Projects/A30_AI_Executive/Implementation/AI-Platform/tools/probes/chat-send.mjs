// Chat: open a new chat, send ONE message, expect the user bubble and some
// assistant reply (model answer or the localized fallback) within 90 s.
// Sends a single message: no bursts, no model loop. QA tenant only.
import { launch, newContext, login, check, skip, shot, gotoScreen, done } from "./lib.mjs";

const browser = await launch();
const { context, errors } = await newContext(browser);
const page = await login(context);
const text = `qa probe ping ${Date.now()}`;
if (!(await gotoScreen(page, /^conversations$|المحادثات/i))) { skip("conversations nav button not found"); await browser.close(); done(); }
const composer = page.getByRole("textbox", { name: /message|رسالة/i }).first();
await composer.waitFor({ timeout: 25000 }).catch(() => {});
if (!(await composer.count())) { skip("composer not found"); await shot(page, "no-composer"); await browser.close(); done(); }
await page.getByRole("button", { name: /new chat|محادثة جديدة/i }).first().click().catch(() => {});
await page.waitForTimeout(800);
await composer.fill(text);
const send = page.getByRole("button", { name: /^(send|إرسال)$/i }).first();
if (await send.isDisabled()) { skip("send is disabled (no project selected on this tenant)"); await shot(page, "send-disabled"); await browser.close(); done(); }
await send.click();
const log = page.getByRole("log").first();
await page.getByText(text).first().waitFor({ timeout: 20000 }).catch(() => {});
check(await page.getByText(text).first().isVisible().catch(() => false), "user message appears in the log");
const before = (await log.innerText().catch(() => "")).length;
let replied = false;
for (let i = 0; i < 18 && !replied; i++) {
  await page.waitForTimeout(5000);
  const t = await log.innerText().catch(() => "");
  replied = t.length > before + 20 && t.replace(text, "").trim().length > 40;
}
check(replied, "an assistant reply (or localized fallback) appeared within 90 s");
await shot(page, "chat-after-reply");
check(errors.length === 0, `no page errors (${errors.length})`);
await browser.close();
done();
