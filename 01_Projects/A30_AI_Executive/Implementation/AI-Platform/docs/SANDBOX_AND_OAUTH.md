# عزل المهارات (Skill Sandbox) وتكاملات OAuth 2.0 الرسمية

## 1. حدود عزل بيئة المهارات (Skill Sandbox)
- **التنفيذ الإنتاجي الموصى به:** تشغيل كل مهارة داخل حاوية **Rootless Ephemeral Container** معزولة بـ **gVisor (`runsc`)** أو **Firecracker MicroVM**، مع:
  - `--network=none` افتراضيًا (أو Network Egress Allowlist محصور بنطاقات معتمدة).
  - `--read-only`، `--cap-drop=ALL`، `--security-opt=no-new-privileges`، `--user=65534:65534`.
  - حدود الموارد: `--memory=128m`، `--cpus=0.5`، `--pids-limit=32`، ومهلة زمنية قصوى 120 ثانية.
  - عدم ربط Docker Socket (`/var/run/docker.sock`) أو ملفات المضيف أو متغيرات أسرار النظام.
- **وساطة الأدوات:** كل استدعاء أداة من داخل المهارة يمر حصرًا عبر `ProductionToolGateway` بصلاحيات المستأجر والوكيل.

## 2. إعداد مزودي OAuth 2.0 الرسميين (Authorization Code + PKCE)
لا تُخزن أي أسرار عميل (`CLIENT_SECRET`) في الواجهة أو تطبيق Android؛ تُضبط فقط على الخادم عبر متغيرات البيئة:
- `OAUTH_TOKEN_ENCRYPTION_KEY`: مفتاح تشفير الرموز في قاعدة البيانات (Fernet).
- `OAUTH_ALLOWED_REDIRECT_URIS`: قائمة Redirect URIs المسموحة مفصولة بفاصلة.
- **Google OAuth 2.0:** `GOOGLE_OAUTH_CLIENT_ID`, `GOOGLE_OAUTH_CLIENT_SECRET`.
- **Microsoft Identity Platform:** `MICROSOFT_OAUTH_CLIENT_ID`, `MICROSOFT_OAUTH_CLIENT_SECRET`.

## Known limitations

- **Skill timeout is not a hard kill (as of 2026-12):** a skill execution thread that exceeds its timeout returns a timeout result, but the thread keeps running as a daemon. A side-effecting tool step can still complete after the caller saw the timeout. Treat timeouts as best-effort cancellation; design skill steps to be idempotent.
- **Free adapter is read-only (as of 2026-12):** because deadlines do not reach gateway calls and a timed-out thread keeps running, the `gateway_mediated` adapter refuses any skill whose steps (or allowed tools, when no steps are declared) include a tool the gateway does not mark `side_effect=False`. This is a software restriction, not hard isolation and not guaranteed cancellation.
