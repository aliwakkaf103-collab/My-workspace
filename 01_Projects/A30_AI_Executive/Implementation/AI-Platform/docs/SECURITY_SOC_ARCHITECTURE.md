# معمارية الأمن الدفاعي وعزل المهارات (P7.1 & P8)

## 1. بوابة عزل المهارات (P7.1 — Skill Sandbox Hardening)
- تعمل خدمة `skill_runner` (`apps/skill_runner/main.py`) كحاوية مستقلة (`infra/containers/Dockerfile.skill_runner`) بمستخدم غير مميز `65534:65534`، ونظام ملفات للقراءة فقط (`read_only: true`)، ودون أي أسرار لقاعدة البيانات أو Redis أو LLM.
- في بيئات `staging` و`production`، يفرض `SkillSandboxRunner` توفر **gVisor (`runsc`)** أو **Firecracker** فعليًا؛ وعند غيابهما يرفض تنفيذ أي مهارة غير موثوقة (`HTTP 503` / `SkillSandboxUnavailableError`).

## 2. منظومة الأمن الدفاعي ووكيل SOC (P8)
- **نطاق الأصول المصرح بها (`authorized_assets`):** لا يقبل النظام مراقبة أي أصل دون إثبات ملكية/تفويض (`authorization_proof`) وتاريخ انتهاء (`authorized_until`)، وتُوقف المراقبة تلقائيًا عند الانتهاء.
- **التصنيف والتحقيق:** تُطبع الأحداث وتُصنّف وفق **MITRE ATT&CK** وترتبط في حوادث (`security_incidents`) بدليل حتمي (`evidence_event_ids`) وخط زمني (`timeline_json`) وخطة استجابة تبدأ بحفظ الأدلة.
- **بوابة الموافقات البشرية:** كل إجراء استجابة مؤثر (`revoke_sessions`, `disable_account`, `isolate_device`, `rotate_secret`) يتطلب موافقة بشرية صريحة في `approval_requests` قبل التنفيذ.
- **عزل البيانات:** جميع جداول SOC الخمسة محمية بـ `FORCE ROW LEVEL SECURITY` ومقيدة بدور `ai_app_user`.

## Review notes (2026-12-05)

- المرجع المصحح: مسار ملف حاوية `skill_runner` هو `infra/containers/Dockerfile.skill_runner` (متحقق حيًا: HTTP 200)، وليس `Dockerfile.skill_runner` وحده — لم يُعثر على الملف في جذر المشروع ولا في `apps/skill_runner/`.
- إملاء التنوين: لا تصحيح لازم في هذه النسخة — `فعليًا` و`تلقائيًا` مكتوبتان أصلًا بتنوين-ثم-ألف (ًا)؛ مسح التنوين الذي أجراه القائد طبّق القاعدة نفسها، وهذا سبب تعارض رقعة المراجعة الأولى (batch 4، task 58) وإعادة العمل هنا.
- متحقق حيًا من `migrations/versions/0007_p8_defensive_soc.py`: جداول SOC الخمسة هي `authorized_assets` و`security_events` و`detection_rules` و`security_incidents` و`incident_responses`؛ و`authorization_proof` و`authorized_until` موجودان؛ و`evidence_event_ids` و`timeline_json` موجودان؛ وقيد `action_type` يشمل `revoke_sessions` و`disable_account` و`isolate_device` و`rotate_secret`؛ وكل جدول محمي بـ `FORCE ROW LEVEL SECURITY` وممنوح لدور `ai_app_user`.
- متحقق حيًا من `apps/worker/worker/soc_agent.py`: عند انتهاء التفويض يُضبط الأصل `status = 'expired'` ويُرفع خطأ «monitoring stopped automatically»؛ والأحداث تُصنف MITRE (`mitre_tactic`/`mitre_technique`)؛ وخطة الاستجابة تبدأ بـ `preserve_evidence` ثم `revoke_sessions` و`rotate_secret` بشرط الموافقة.
- متحقق حيًا من `apps/skill_runner/main.py` و`apps/worker/worker/skill_sandbox.py` و`infra/containers/Dockerfile.skill_runner`: المستخدم `65534:65534` في ملف الحاوية وفي أمر gVisor (`--user=65534:65534`)؛ و`--read-only` في أمر gVisor؛ ولا أسرار لقاعدة البيانات أو Redis أو LLM في خدمة `skill_runner` (رمزها الخاص `SKILL_RUNNER_TOKEN` فقط)؛ وغياب وقت التشغيل المعزول يعطي `HTTP 503` / `SkillSandboxUnavailableError` (التعيين إلى 503 في `apps/skill_runner/main.py`).
- ملاحظة للمالك (لم يُغيَّر نص التصميم): جملة gVisor/Firecracker في القسم 1 أدق مما في الكود؛ ففي `skill_sandbox.py` يرفض `execute_skill` التنفيذ في `staging`/`production` حتى مع وجود gVisor («A real isolated execution adapter must be implemented before production enablement»)، والتنفيذ الممكن الوحيد هناك هو المحول الأضعف `gateway_mediated` بعد إقرار صريح (`SKILL_EXEC_ACK_WEAKER_ISOLATION=1`). يُترك القرار للمالك.
- ملاحظة للمالك (لم يُغيَّر نص التصميم): فعل «تُطبع الأحداث» في القسم 2 غير واضح (المقصود غالبًا تُسجَّل/تُتبَّع)؛ لم يُصحح لأن القصد غير مؤكد.
- لم يُتحقق تنفيذيًا: أن بوابة الموافقات تُفرض فعلًا قبل تنفيذ كل إجراء مؤثر — مخطط قاعدة البيانات يدعمها (`incident_responses.approval_id` يشير إلى `approval_requests`، وخطة الوكيل تضع `requires_approval: true`)، لكن `soc_agent.py` لا يحتوي دالة تنفيذ إجراءات؛ ولم يُعثر على `disable_account` و`isolate_device` في خطة الوكيل المدمجة (موجودان في قيد قاعدة البيانات فقط).
- لم يُتحقق من ملف نشر يضبط `read_only: true` لحاوية `skill_runner`؛ لم يُعثر على `docker-compose` في المسارات المفحوصة ولا على خدمة `skill_runner` في `render.yaml` (فيه `Dockerfile.api` فقط)؛ و`--read-only` متحقق في أمر gVisor في `skill_sandbox.py`.
- لم تُمس الأرقام والتواريخ والحقائق الأخرى كما هي مكتوبة؛ لا تغييرات تصميمية.
