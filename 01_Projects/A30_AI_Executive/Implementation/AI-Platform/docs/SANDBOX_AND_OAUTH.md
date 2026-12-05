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

## Review notes (2026-12-05)

- **فحص الروابط:** لا توجد روابط في هذا الملف (لا URLs ولا إحالات إلى ملفات ‎.md أخرى)، فلا شيء يحتاج تحققًا. اقتراح لم يُطبَّق: إضافة إحالة إلى `docs/GOOGLE_OAUTH_PUBLISH_CHECKLIST.md` لمسار النشر من Testing إلى Production.
- **أعلام الحاوية مُتحقَّق منها:** كل الأعلام في القسم 1 تطابق `build_gvisor_command` في `apps/worker/worker/skill_sandbox.py` حرفيًا (`--network=none`، `--read-only`، `--cap-drop=ALL`، `--security-opt=no-new-privileges`، `--user=65534:65534`، `--memory=128m`، `--cpus=0.5`، `--pids-limit=32`)؛ والمهلة القصوى 120 ثانية تطابق `validate_skill_manifest` (‏timeout بين 1 و120 ثانية) وسقوف التدقيق في `apps/worker/worker/sandbox_limits_audit.py`.
- **وساطة الأدوات مُتحقَّق منها:** كل استدعاء أداة يمر عبر `ProductionToolGateway` في `packages/providers/providers/tool_gateway.py` مع معرّف المستأجر وقائمة الأدوات المسموحة ومستوى الاستقلالية؛ والمحوّل المجاني يرفض أي أداة غير موسومة `side_effect=False` (بما فيها الأدوات غير المعروفة) — انظر `tests/unit/test_skill_free_adapter_read_only.py`.
- **قيد المهلة (timeout) مُتحقَّق منه:** المحوّل المجاني يشغّل المهارة على خيط daemon في `execute_skill` (`threading.Thread(..., daemon=True)`)؛ عند انتهاء المهلة يرى المتصل نتيجة timeout بينما يستمر الخيط بالعمل — كما يقول قسم «Known limitations» تمامًا.
- **متغيرات OAuth مُتحقَّق منها:** يُقرأ `OAUTH_TOKEN_ENCRYPTION_KEY` في `apps/api/app/services/crypto_vault.py`؛ تفصيل: القيمة عبارة مرور يُشتق منها مفتاح Fernet عبر PBKDF2-HMAC-SHA256 (‏100,000 تكرار)، مع تراجع إلى `APP_SECRET_KEY` ثم `settings.secret_key` — وليست مفتاح Fernet خامًا بحد ذاتها. وتُقرأ `GOOGLE_OAUTH_CLIENT_ID` / `GOOGLE_OAUTH_CLIENT_SECRET` ونظيرتاها لـ Microsoft على الخادم فقط في `apps/api/app/main.py` (نمط `{PROVIDER}_OAUTH_CLIENT_ID/SECRET` في connect/callback). وPKCE S256 وقائمة Redirect URIs المسموحة والتحقق من الـ scopes مُتحقَّق منها في `packages/providers/providers/oauth.py` و`apps/api/app/main.py`.
- **تصحيح إملائي في هذه الرقعة:** كلمتا «افتراضيًا» و«حصرًا» صُححتا إلى التنوين قبل الألف (ًا) حسب `apps/web/src/i18n/arCopy.test.ts` (كانتا مكتوبتين بالألف ثم التنوين). لم تتغير أي حقائق أو أرقام أو تواريخ.
- **بند مفتوح — مسار الحاوية غير منفَّذ بعد:** القسم 1 يصف حاوية gVisor/Firecracker بأنها التنفيذ الإنتاجي الموصى به، لكن الكود الحي يرفض التنفيذ في production/staging حتى عند اكتشاف gVisor (‏`execute_skill` في `apps/worker/worker/skill_sandbox.py`: «A real isolated execution adapter must be implemented before production enablement»). مسار التنفيذ الوحيد العامل اليوم هو المحوّل المجاني الاختياري `gateway_mediated` (‏`SKILL_EXEC_ADAPTER=gateway_mediated` + `SKILL_EXEC_ACK_WEAKER_ISOLATION=1`)، وهو غير مذكور في هذا الملف. القرار للـ lead/المالك: هل يُذكر هذا الفارق عن الواقع الحالي في القسم 1 أم يبقى القسم 1 تصميمًا مستهدفًا؟
- **فُحص وحُسم بلا إجراء:** يذكر `docs/GOOGLE_OAUTH_PUBLISH_CHECKLIST.md` أن `https://a30-ai-platform-api.onrender.com/api/v1/auth/google/callback` من الـ redirect URIs المسجلة، وهو غائب عن القيمة الافتراضية لـ `OAUTH_ALLOWED_REDIRECT_URIS` في `packages/providers/providers/oauth.py`؛ السبب أن تدفق «Sign in with Google» يستخدم متغيره الخاص `GOOGLE_SIGNIN_REDIRECT_URI` (‏`apps/api/app/services/google_signin.py`) لا قائمة التكاملات المسموحة — فلا تعارض.
