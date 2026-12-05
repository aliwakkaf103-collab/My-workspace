# Glossary / مسرد المصطلحات

Terms as they appear in the app and docs. Arabic labels are the UI strings in `apps/web/src/i18n/translations.ts`.

| English | العربية | Meaning |
|---|---|---|
| Workspace / tenant | مساحة العمل | One account's isolated data. Other users cannot see it. |
| Project | مشروع | A work area inside a workspace; chats, tasks, memory and documents belong to the active project. |
| Conversation | محادثة | A chat thread with the assistant. |
| Memory item | عنصر ذاكرة | A fact the assistant remembers about you. |
| Pin | تثبيت | A pinned memory item is always added to chat context (up to 10). |
| Install (PWA) | تثبيت التطبيق | Install the A30 app on the device (PWA install button). |
| Expiry | تاريخ الانتهاء | After this date a memory item never enters a reply. |
| Candidate (pending review) | بانتظار المراجعة | A memory item waiting for your approval. |
| Document | مستند | An uploaded file, indexed so search and answers can use it. |
| Knowledge (section) | المعرفة | The Knowledge section of the app (navigation group). |
| Task | مهمة | A unit of work an agent runs; actions with outside effects need approval. |
| Approval | موافقة | Your explicit yes or no before an outside action. |
| Agent | وكيل | A specialised worker (seven in the catalog). |
| Tool | أداة | A capability an agent can call; read-only or makes changes. |
| Skill | مهارة | A saved, reusable procedure. Execution is OFF in production. |
| Budget | ميزانية | Daily and monthly spend limits (USD). |
| Audit log | سجل التدقيق | Record of who did what and when. |
| SOC | الأمن الدفاعي | Defensive security centre for assets you are authorised to monitor. |
| Device pairing | اقتران جهاز | Linking a phone with a one-time code valid 10 minutes. |
| Invite code | رمز الدعوة | One-time-shown code that lets a new user register. Owner only. |
| Cold start | بدء بارد | The first request after the free server slept; up to 45 s. |
| Soon badge | قريبًا | Marker on a feature that is not working yet. |
| Remember button | تذكّر | Floating button that saves a sentence to memory. |
| Command palette | قائمة الأوامر | Ctrl+K quick navigation on desktop. |
| RLS | عزل الصفوف | Database rule that stops one tenant reading another's rows. |
| Gate | البوابة | The local check before any merge: tsc, vitest, pytest. |
| Smoke test | اختبار الدخان | Emulator run on production with a qa account. |
| APK | ملف التطبيق | The Android install file. The debug build is unsigned for distribution. |

## Review notes (2026-12-05)

- The intro says the Arabic labels are the UI strings in `apps/web/src/i18n/translations.ts`. 21 of the 28 labels appear there verbatim; the 7 below do not, so they read as glossary glosses rather than quoted UI strings — lead to confirm they are intended as glosses: عنصر ذاكرة، اقتران جهاز، بدء بارد، عزل الصفوف، البوابة، اختبار الدخان، ملف التطبيق.
- No Arabic sentence needed rewording: the file is a table of short labels, MSA register throughout. No wrong tanwin form (اً) found; the one tanwin (قريبًا) is already tanwin-then-alef (ًا). Western digits only.
