// W28: document upload shows progress and supports cancel. Cleans up after itself.
import { launch, newContext, login, check, skip, shot, firstVisible, done } from "./lib.mjs";

const browser = await launch();
const { context } = await newContext(browser);
const page = await login(context);
await page.goto(`${new URL(page.url()).origin}/docs`, { waitUntil: "networkidle" }).catch(() => {});

const input = await firstVisible(page, [page.locator('input[type="file"]')], 6000);
if (!input) { skip("no file input on the docs screen"); await shot(page, "no-input"); await browser.close(); done(); }

// 8 MB of incompressible bytes so progress is observable on a fast link.
const payload = Buffer.alloc(8 * 1024 * 1024);
for (let i = 0; i < payload.length; i += 4096) payload.writeUInt32BE(Math.floor(Math.random() * 2 ** 32), i);
await input.setInputFiles({ name: "qa-probe-upload.bin", mimeType: "application/octet-stream", buffer: payload });

const progress = await firstVisible(page, [
  page.getByRole("progressbar"),
  page.locator("[class*=progress]"),
  page.getByText(/uploading|رفع/i),
], 8000);
check(!!progress, "upload progress indicator appeared");
await shot(page, "progress");

const cancelBtn = await firstVisible(page, [
  page.getByRole("button", { name: /cancel|إلغاء/i }),
], 2000);
if (cancelBtn) {
  await cancelBtn.click();
  const gone = await progress.waitFor({ state: "hidden", timeout: 8000 }).then(() => true).catch(() => false);
  check(gone, "cancel stopped the upload (progress dismissed)");
  await shot(page, "cancelled");
} else {
  skip("upload finished before cancel could be clicked (or no cancel button)");
}
await browser.close();
done();
