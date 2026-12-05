# Glossary Arabic review / مراجعة عربية المصرد

Cross-check of `GLOSSARY_AR_EN.md` Arabic terms against the UI strings in
`apps/web/src/i18n/translations.ts` and the pending-review list `AR_REVIEW.md` (2026-12-05).

- **exact** = the term is a UI string verbatim (key named).
- **part** = the term appears inside longer UI strings only (not standalone).
- **docs-only** = not in the UI dictionary; used in docs only.
- **the owner** = the matching key is in AR_REVIEW.md awaiting the owner's OK, so the wording may still change.

| English term | العربية | Match | Key(s) | Awaiting the owner |
|---|---|---|---|---|
| Workspace / tenant | مساحة العمل | exact | deviceWorkspaceSlug | yes |
| Project | مشروع | part |  |  |
| Conversation | محادثة | exact | taskTypeConversation | yes |
| Memory item | عنصر ذاكرة | docs-only |  |  |
| Pin | تثبيت | exact | memoryPin, pwaInstallButton | yes |
| Expiry | تاريخ الانتهاء | exact | memoryExpiryButton |  |
| Candidate (pending review) | بانتظار المراجعة | exact | memoryCandidatesCount |  |
| Document / knowledge | مستند | exact | sourceDoc, attachmentDoc | yes |
| Document / knowledge | معرفة | part |  |  |
| Task | مهمة | part |  |  |
| Approval | موافقة | exact | approve |  |
| Agent | وكيل | part |  |  |
| Tool | أداة | part |  |  |
| Skill | مهارة | part |  |  |
| Budget | ميزانية | part |  |  |
| Audit log | سجل التدقيق | exact | navAudit |  |
| SOC | الأمن الدفاعي | part |  |  |
| Device pairing | اقتران جهاز | docs-only |  |  |
| Invite code | رمز الدعوة | part |  |  |
| Cold start | بدء بارد | docs-only |  |  |
| Soon badge | قريبًا | exact | soonBadge |  |
| Remember button | تذكّر | exact | w8CaptureButton |  |
| Command palette | قائمة الأوامر | part |  |  |
| RLS | عزل الصفوف | docs-only |  |  |
| Gate | البوابة | docs-only |  |  |
| Smoke test | اختبار الدخان | docs-only |  |  |
| APK | ملف التطبيق | docs-only |  |  |
