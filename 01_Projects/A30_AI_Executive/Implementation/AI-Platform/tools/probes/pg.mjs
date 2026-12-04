import { launch, newContext, shot, done } from "./lib.mjs";
const B = "https://aliwakkaf103-collab.github.io/My-workspace/chat-samples/";
const browser = await launch(); const { context } = await newContext(browser); const page = await context.newPage();
await page.goto(B, { waitUntil: "load" });
const links = await page.$$eval("a[href]", a => [...new Set(a.map(x => x.getAttribute("href")).filter(h => h && !h.startsWith("http") && !h.startsWith("#")))]);
console.log("index links", links.length);
await shot(page, "pages-index");
for (const h of links) {
  const errs = []; const p = await context.newPage(); p.on("pageerror", e => errs.push(String(e)));
  const r = await p.goto(new URL(h, B).href, { waitUntil: "load" }).catch(() => null);
  const t = (await p.title()).slice(0, 40); const len = (await p.content()).length;
  console.log(r ? r.status() : "ERR", h, JSON.stringify(t), len, "errors", errs.length);
  await p.close();
}
await browser.close(); done();
