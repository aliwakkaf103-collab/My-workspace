// M1 phone-control proof on the CI emulator against PROD, in the owner's own tenant.
// Enrolls a clearly named test device, pairs the real app through its native settings
// screen, queues commands from the web API, checks the acks, then revokes the device.
// Credentials: A30_QA_EMAIL / A30_QA_PASSWORD from repo secrets, never printed.
import { execFileSync } from "node:child_process";
import fs from "node:fs";

const OUT = process.env.SMOKE_OUT || "/tmp/m1";
const PKG = "com.a30.executive";
const BASE = "https://a30-ai-executive.pages.dev/api/v1";
const EMAIL = process.env.A30_QA_EMAIL || "";
const PASSWORD = process.env.A30_QA_PASSWORD || "";
fs.mkdirSync(OUT, { recursive: true });
const results = [];
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const adb = (...a) => execFileSync("adb", a, { encoding: "utf8", maxBuffer: 64 * 1024 * 1024 }).trim();
const adbq = (...a) => { try { return adb(...a); } catch (e) { return ""; } };
function rec(step, status, note = "") {
  results.push({ step, status, note });
  fs.writeFileSync(`${OUT}/results.json`, JSON.stringify(results, null, 2));
  console.log(`${status} ${step}${note ? ": " + note : ""}`);
}
let shotN = 0;
function shot(name) {
  const f = `${OUT}/${String(++shotN).padStart(2, "0")}-${name}.png`;
  try { fs.writeFileSync(f, execFileSync("adb", ["exec-out", "screencap", "-p"], { maxBuffer: 64 * 1024 * 1024 })); } catch (e) { console.log("screencap failed", name); }
}
async function step(name, fn) {
  try { const note = await fn(); rec(name, "PASS", typeof note === "string" ? note : ""); return true; }
  catch (e) { rec(name, "FAIL", String(e.message || e).split("\n")[0].slice(0, 240)); shot("FAIL-" + name.replace(/\W+/g, "-")); return false; }
}

let token = "", csrf = "";
async function api(method, path, body, tok = token) {
  const h = { "Content-Type": "application/json", "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36", Origin: "https://a30-ai-executive.pages.dev" };
  if (tok) h.Authorization = "Bearer " + tok;
  const r = await fetch(BASE + path, { method, headers: h, body: body === undefined ? undefined : JSON.stringify(body), signal: AbortSignal.timeout(30000) });
  let j = {}; try { j = await r.json(); } catch (e) { /* ignore */ }
  return { s: r.status, j };
}

// uiautomator helpers
function dump() {
  adbq("shell", "uiautomator", "dump", "/sdcard/ui.xml");
  return adbq("shell", "cat", "/sdcard/ui.xml");
}
function nodes(xml) {
  const out = [];
  const re = /<node [^>]*?text="([^"]*)"[^>]*?content-desc="([^"]*)"[^>]*?bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"/g;
  let m;
  while ((m = re.exec(xml))) out.push({ text: m[1], desc: m[2], x: (+m[3] + +m[5]) / 2, y: (+m[4] + +m[6]) / 2, w: +m[5] - +m[3] });
  return out;
}
async function findNode(rx, ms = 30000) {
  const end = Date.now() + ms;
  while (Date.now() < end) {
    const n = nodes(dump()).find((x) => rx.test(x.text) || rx.test(x.desc));
    if (n) return n;
    await sleep(1500);
  }
  throw new Error("UI node not found: " + rx);
}
async function tap(rx, ms) { const n = await findNode(rx, ms); adb("shell", "input", "tap", String(Math.round(n.x)), String(Math.round(n.y))); return n; }
const textOf = () => nodes(dump()).map((n) => n.text).filter(Boolean).join(" | ");

let deviceId = "";
try {
  if (!EMAIL || !PASSWORD) { rec("0 credentials", "SKIP", "A30_QA_EMAIL/PASSWORD not set"); process.exit(0); }
  adbq("shell", "settings", "put", "global", "window_animation_scale", "0");
  adbq("shell", "settings", "put", "global", "transition_animation_scale", "0");

  let code = "", slug = "";
  await step("1 login and enroll a test device (prod, owner tenant)", async () => {
    const l = await api("POST", "/auth/session", { email: EMAIL, password: PASSWORD }, "");
    if (l.s !== 200) throw new Error("login " + l.s);
    token = l.j.data.access_token;
    const e = await api("POST", "/devices/enroll", { platform: "android", device_name: "CI emulator M1 test (auto-removed)", model: "Pixel 5 emulator", os_version: "30" });
    if (e.s !== 201) throw new Error("enroll " + e.s + " " + JSON.stringify(e.j).slice(0, 120));
    deviceId = e.j.data.id || e.j.data.device_id;
    const p = await api("POST", `/devices/${deviceId}/pairing-code`, {});
    if (p.s !== 201) throw new Error("pairing-code " + p.s);
    code = p.j.data.code; slug = p.j.data.tenant_slug;
    if (!code || !slug) throw new Error("no code/slug");
    return "device enrolled, one-time code issued";
  });

  if (deviceId) {
    await step("2 app launches, edge menu opens Settings", async () => {
      adb("shell", "monkey", "-p", PKG, "-c", "android.intent.category.LAUNCHER", "1");
      await sleep(12000);
      shot("launch");
      await tap(/^\u22EE$/, 60000);
      await sleep(1000);
      shot("menu");
      await tap(/Settings and phone control|الإعدادات والتحكم بالهاتف/, 15000);
      await sleep(1500);
      shot("settings");
      const t = textOf();
      if (!/Phone control|التحكم بالهاتف/.test(t)) throw new Error("phone control section not shown");
    });

    await step("3 pair: enter slug + code in the native screen, tap Pair", async () => {
      const slugField = await findNode(/Workspace slug|معرّف المساحة/, 15000);
      adb("shell", "input", "tap", String(Math.round(slugField.x)), String(Math.round(slugField.y)));
      await sleep(500);
      adb("shell", "input", "text", slug);
      adb("shell", "input", "keyevent", "111"); // hide keyboard
      await sleep(800);
      const codeField = await findNode(/Pairing code|رمز الاقتران/, 15000);
      adb("shell", "input", "tap", String(Math.round(codeField.x)), String(Math.round(codeField.y)));
      await sleep(500);
      adb("shell", "input", "text", code);
      adb("shell", "input", "keyevent", "111");
      await sleep(800);
      shot("filled");
      await tap(/^(Pair|اقتران)$/, 15000);
      await sleep(5000);
      shot("after-pair");
      const t = textOf();
      if (!/Paired|تم الاقتران|Unpair|إلغاء الاقتران/.test(t)) throw new Error("app did not show paired state: " + t.slice(0, 160));
    });

    await step("3b server sees the device paired", async () => {
      const r = await api("GET", "/devices/pairing-status");
      if (r.s !== 200) throw new Error("pairing-status " + r.s);
      return JSON.stringify(r.j.data).slice(0, 160);
    });

    await step("4 Start the phone-control service", async () => {
      await tap(/^(Start|تشغيل)$/, 15000);
      await sleep(4000);
      shot("started");
      const t = textOf();
      if (!/Stop|إيقاف/.test(t)) throw new Error("button did not switch to Stop");
    });

    const cmds = [
      ["device.notify", { title: "A30 M1 test", text: "notify from CI" }],
      ["device.clipboard_set", { text: "m1-clip-test" }],
      ["device.open_url", { url: "https://a30-ai-executive.pages.dev/" }],
      ["device.vibrate", { ms: 200 }],
      ["device.torch", { on: true }],
      ["device.ring", { seconds: 1 }],
    ];
    const ids = {};
    await step("5 queue 6 commands from the web API", async () => {
      for (const [kind, payload] of cmds) {
        const r = await api("POST", `/devices/${deviceId}/commands`, { kind, payload });
        if (r.s !== 201) throw new Error(kind + " queue " + r.s + " " + JSON.stringify(r.j).slice(0, 100));
        ids[kind] = r.j.data.id;
      }
    });
    await step("6 phone polls (15 s) and acks each command", async () => {
      const end = Date.now() + 150000;
      let last = {};
      while (Date.now() < end) {
        const r = await api("GET", `/devices/${deviceId}/commands`);
        const items = r.j?.data?.items || r.j?.data?.commands || [];
        last = Object.fromEntries(items.map((c) => [c.kind, c.status + (c.result?.error ? ":" + c.result.error : "")]));
        if (cmds.every(([k]) => last[k] && !["queued", "pending", "sent"].includes(String(last[k]).split(":")[0]))) break;
        await sleep(8000);
      }
      shot("after-commands");
      fs.writeFileSync(`${OUT}/command-results.json`, JSON.stringify(last, null, 2));
      const notif = adbq("shell", "dumpsys", "notification", "--noredact");
      fs.writeFileSync(`${OUT}/notifications.txt`, notif.slice(0, 60000));
      const sawNotify = /A30 M1 test/.test(notif);
      rec("6a notification visible in the system tray (dumpsys)", sawNotify ? "PASS" : "FAIL", "");
      const bad = cmds.filter(([k]) => !last[k] || /^(queued|pending|sent)/.test(last[k]));
      if (bad.length) throw new Error("no ack for: " + bad.map((b) => b[0]).join(","));
      return Object.entries(last).map(([k, v]) => `${k}=${v}`).join("; ");
    });
  }
} finally {
  if (deviceId) {
    try {
      const r = await api("POST", `/devices/${deviceId}/revoke`, {});
      rec("9 cleanup: test device revoked", r.s === 200 || r.s === 204 ? "PASS" : "FAIL", "http " + r.s);
    } catch (e) { rec("9 cleanup: test device revoked", "FAIL", String(e.message)); }
  }
  const log = adbq("logcat", "-d", "-v", "time");
  fs.writeFileSync(`${OUT}/logcat.txt`, log);
  const failed = results.filter((r) => r.status === "FAIL").length;
  console.log(`SUMMARY pass=${results.filter((r) => r.status === "PASS").length} fail=${failed} skip=${results.filter((r) => r.status === "SKIP").length}`);
  process.exit(failed ? 1 : 0);
}
