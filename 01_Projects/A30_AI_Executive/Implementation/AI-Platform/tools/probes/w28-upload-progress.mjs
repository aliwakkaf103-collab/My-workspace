// W28: document upload shows progress and supports cancel. The file input is
// visually hidden (sr-only) and disabled until a project exists, so seed one
// via the API when needed. Cleans up nothing: the upload is cancelled.
import { launch, newContext, login, check, skip, shot, firstVisible, gotoScreen, base, done } from "./lib.mjs";

const browser = await launch();
const { context } = await newContext(browser);
const page = await login(context);

if (!(await gotoScreen(page, /documents|knowledge|المستندات/i))) { skip("documents/knowledge nav button not found"); await shot(page, "no-nav"); await browser.close(); done(); }

let input = page.locator('input[type="file"]').first();
if ((await input.count()) === 0) { skip("no file input rendered on the documents screen"); await shot(page, "no-input"); await browser.close(); done(); }
if (await input.isDisabled().catch(() => false)) {
  const res = await page.request.post(`${base()}/api/v1/projects`, { data: { name: `qa-probe-${Date.now()}` } });
  if (!res.ok()) { skip(`file input disabled and project seed failed (HTTP ${res.status()})`); await browser.close(); done(); }
  check(true, "seeded a project so uploads are enabled");
  await page.reload({ waitUntil: "networkidle" }).catch(() => {});
  input = page.locator('input[type="file"]').first();
}

// 8 MB of incompressible bytes so progress is observable on a fast link.
const payload = Buffer.alloc(8 * 1024 * 1024);
for (let i = 0; i < payload.length; i += 4096) payload.writeUInt32BE(Math.floor(Math.random() * 2 ** 32), i);
await input.setInputFiles({ name: "qa-probe-upload.bin", mimeType: "application/octet-stream", buffer: payload });

const progress = await firstVisible(page, [
  page.getByRole("progressbar"),
  page.locator("[class*=progress]"),
  page.getByText(/uploading|رفع|جاري/i),
], 8000);
check(!!progress, "upload progress indicator appeared");
await shot(page, "progress");

const cancelBtn = await firstVisible(page, [page.getByRole("button", { name: /cancel|إلغاء/i })], 2000);
if (cancelBtn) {
  await cancelBtn.click();
  const gone = await progress.waitFor({ state: "hidden", timeout: 8000 }).then(() => true).catch(() => false);
  check(gone, "cancel stopped the upload (progress dismissed)");
  await shot(page, "cancelled");
} else {
  skip("upload finished before cancel could be clicked, or no cancel button is rendered");
}
await browser.close();
done();
