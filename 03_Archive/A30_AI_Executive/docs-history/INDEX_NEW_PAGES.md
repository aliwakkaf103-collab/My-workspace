# Index of new pages — batch 9 (tasks 279–328)

New documentation pages created in batch 9, base commit `a0ebc176` (2026-12-05). All paths are under `01_Projects/A30_AI_Executive/Implementation/AI-Platform/docs/`. Each page states its sources next to the facts and ends with "Review notes (2026-12-05)".

## FAQ — Arabic (tasks 279–288, 327)

- 279 — [الأسئلة الشائعة: مشاكل تسجيل الدخول](faq/FAQ_SIGN_IN_HELP_AR.md)
- 280 — [الأسئلة الشائعة: استعادة الحساب](faq/FAQ_ACCOUNT_RECOVERY_AR.md)
- 281 — [الأسئلة الشائعة: تثبيت التطبيق على أندرويد](faq/FAQ_INSTALL_APP_AR.md)
- 282 — [الأسئلة الشائعة: ليش أول تحميل بطيء؟](faq/FAQ_SLOW_START_AR.md)
- 283 — [الأسئلة الشائعة: تبديل اللغة والوضع الليلي](faq/FAQ_LANGUAGE_AND_NIGHT_MODE_AR.md)
- 284 — [إرفاق الملفات والمستندات](faq/FAQ_ATTACHMENTS_AR.md)
- 285 — [شاشة الذاكرة: شو بتعمل وكيف بتحذف عنصر](faq/FAQ_MEMORY_AR.md)
- 286 — [شاشة المهام: شو فيها وشو لسا مو موجود](faq/FAQ_TASKS_AR.md)
- 287 — [جرس الإشعارات: شو بيطلعلك وليش](faq/FAQ_NOTIFICATIONS_AR.md)
- 288 — [التحكم بالهاتف: الاقتران والأوامر](faq/FAQ_PHONE_CONTROL_AR.md)
- 327 — [أسئلة شائعة: الخصوصية](faq/FAQ_PRIVACY_AR.md)

## Handover (tasks 289–298)

- 289 — [Handover checklist](handover/HANDOVER_CHECKLIST.md)
- 290 — [Accounts map](handover/ACCOUNTS_MAP.md)
- 291 — [Free-tier expiry calendar](handover/FREE_TIER_EXPIRY_CALENDAR.md)
- 292 — [Weekly routine (20 minutes)](handover/WEEKLY_ROUTINE.md)
- 293 — [Monthly routine](handover/MONTHLY_ROUTINE.md)
- 294 — [Incident quick card — the app is down](handover/INCIDENT_QUICK_CARD.md)
- 295 — [Rollback quick card — undo a bad deploy](handover/ROLLBACK_QUICK_CARD.md)
- 296 — [Restore quick card — restore the database from a dump](handover/RESTORE_QUICK_CARD.md)
- 297 — [Who does what — owner vs assistant](handover/WHO_DOES_WHAT.md)
- 298 — [Support quick card — how users reach support](handover/SUPPORT_QUICK_CARD.md)

## Screen cards — Arabic (tasks 299–308)

- 299 — [بطاقة شاشة المحادثات](cards/CARD_CONVERSATIONS_AR.md)
- 300 — [بطاقة شاشة الذاكرة](cards/CARD_MEMORY_AR.md)
- 301 — [بطاقة شاشة المهام](cards/CARD_TASKS_AR.md)
- 302 — [بطاقة شاشة المستندات](cards/CARD_DOCUMENTS_AR.md)
- 303 — [بطاقة شاشة الإعدادات](cards/CARD_SETTINGS_AR.md)
- 304 — [بطاقة: شاشات الإدارة](cards/CARD_ADMIN_AR.md)
- 305 — [بطاقة: الإشعارات](cards/CARD_NOTIFICATIONS_AR.md)
- 306 — [بطاقة: شاشة الأجهزة](cards/CARD_DEVICES_AR.md)
- 307 — [بطاقة: الدعوات](cards/CARD_INVITES_AR.md)
- 308 — [بطاقة: شاشة الميزانيات](cards/CARD_BUDGETS_AR.md)

## Developer guides (tasks 309–318)

- 309 — [How to add a copy key](dev/HOWTO_ADD_A_COPY_KEY.md)
- 310 — [Copy rules](dev/COPY_RULES.md)
- 311 — [Deploy checklist](dev/DEPLOY_CHECKLIST.md)
- 312 — [API error codes](dev/API_ERROR_CODES.md)
- 313 — [Settings reference](dev/SETTINGS_REFERENCE.md)
- 314 — [Database Tables Overview](dev/DB_TABLES_OVERVIEW.md)
- 315 — [How to Add a Migration](dev/HOWTO_MIGRATIONS.md)
- 316 — [CI Workflow Map](dev/CI_WORKFLOW_MAP.md)
- 317 — [Probe Scripts Guide](dev/PROBE_SCRIPTS_GUIDE.md)
- 318 — [Android Build Guide](dev/ANDROID_BUILD_GUIDE.md)

## Status pages (tasks 319–324)

- 319 — [Account deletion status](status/ACCOUNT_DELETION_STATUS.md)
- 320 — [Two-step sign-in (MFA) status](status/MFA_STATUS.md)
- 321 — [Engines status](status/ENGINES_STATUS.md)
- 322 — [Monitors status](status/MONITORS_STATUS.md)
- 323 — [Skill execution status](status/SKILL_EXECUTION_STATUS.md)
- 324 — [حالة الصوت والكلام — Voice and Speech Status](status/VOICE_AND_SPEECH_STATUS.md)

## Glossaries (tasks 325–326)

- 325 — [مسرد الواجهة العربية حسب الشاشة](GLOSSARY_BY_SCREEN_AR.md)
- 326 — [مسرد كلمات الخطأ العربية](GLOSSARY_ERRORS_AR.md)

## This index (task 328)

- 328 — this page, `INDEX_NEW_PAGES.md`.

## Review notes (2026-12-05)

- The 49 linked pages are the batch-9 output; this index was written last, after all of them existed. Each link was checked against the patch file list.
- `docs/INDEX.md` was not updated — each batch-9 task was limited to its one new file, so listing the new folders there is still open.
- Honest-status highlights from the batch: account deletion is not built (319), MFA is a flag only, never enforced (320), TTS listen is disabled in the UI (324), the Android build has no `gradlew` wrapper and produces an unsigned APK (318), web-created invite codes never expire (307).
