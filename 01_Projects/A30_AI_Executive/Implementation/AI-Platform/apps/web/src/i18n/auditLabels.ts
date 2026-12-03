// Backend audit action / resource keys -> display text. Unknown keys fall back to the raw value.
type Pair = { ar: string; en: string };

const ACTIONS: Record<string, Pair> = {
  "admin.invite_created": { ar: "إنشاء دعوة", en: "Invite created" },
  "agent_definition.approved": { ar: "اعتماد تعريف وكيل", en: "Agent definition approved" },
  "agent_definition.created": { ar: "إنشاء تعريف وكيل", en: "Agent definition created" },
  "auth.logout": { ar: "تسجيل خروج", en: "Signed out" },
  "auth.password_reset": { ar: "إعادة تعيين كلمة المرور", en: "Password reset" },
  "auth.refresh_reuse_detected": { ar: "رصد إعادة استخدام رمز التجديد", en: "Refresh token reuse detected" },
  "auth.registered": { ar: "تسجيل حساب جديد", en: "Account registered" },
  "auth.session.created": { ar: "تسجيل دخول", en: "Signed in" },
  "auth.session.refreshed": { ar: "تجديد الجلسة", en: "Session refreshed" },
  "budget.updated": { ar: "تحديث الميزانية", en: "Budget updated" },
  "conversation.deleted": { ar: "حذف محادثة", en: "Conversation deleted" },
  "device.enrolled": { ar: "تسجيل جهاز", en: "Device enrolled" },
  "document.deleted": { ar: "حذف مستند", en: "Document deleted" },
  "document.uploaded": { ar: "رفع مستند", en: "Document uploaded" },
  "integration.created": { ar: "إضافة ربط", en: "Integration added" },
  "integration.oauth_connected": { ar: "تم ربط الحساب", en: "Account connected" },
  "integration.revoked": { ar: "إلغاء ربط", en: "Integration revoked" },
  "memory.deleted": { ar: "حذف ذاكرة", en: "Memory deleted" },
  "memory.updated": { ar: "تحديث ذاكرة", en: "Memory updated" },
  "project.created": { ar: "إنشاء مشروع", en: "Project created" },
  "project.deleted": { ar: "حذف مشروع", en: "Project deleted" },
  "project.updated": { ar: "تحديث مشروع", en: "Project updated" },
  "skill.activated": { ar: "تفعيل مهارة", en: "Skill activated" },
  "skill.disabled": { ar: "تعطيل مهارة", en: "Skill disabled" },
  "skill.executed": { ar: "تشغيل مهارة", en: "Skill executed" },
  "skill.published": { ar: "نشر مهارة", en: "Skill published" },
  "skill.updated": { ar: "تحديث مهارة", en: "Skill updated" },
  "soc.asset_registered": { ar: "تسجيل أصل أمني", en: "Security asset registered" },
  "soc.incident_correlated": { ar: "ربط حادثة أمنية", en: "Incident correlated" },
  "task.cancelled": { ar: "إلغاء مهمة", en: "Task cancelled" },
  "task.completed": { ar: "اكتمال مهمة", en: "Task completed" },
  "task.created": { ar: "إنشاء مهمة", en: "Task created" },
  "task.planned": { ar: "تخطيط مهمة", en: "Task planned" },
  "task.retried": { ar: "إعادة محاولة مهمة", en: "Task retried" },
  "task.step_failed": { ar: "فشلت خطوة في مهمة", en: "Task step failed" },
  "tasks.budget_blocked": { ar: "مهمة موقوفة بسبب الميزانية", en: "Task blocked by budget" },
  "tasks.cancelled": { ar: "إلغاء مهمة", en: "Task cancelled" },
  "tasks.completed": { ar: "اكتمال مهمة", en: "Task completed" },
  "tasks.denied": { ar: "رفض مهمة", en: "Task denied" },
  "tasks.failed": { ar: "فشلت مهمة", en: "Task failed" },
  "tasks.planned": { ar: "تخطيط مهمة", en: "Task planned" },
  "tasks.retried": { ar: "إعادة محاولة مهمة", en: "Task retried" },
};

const RESOURCES: Record<string, Pair> = {
  session: { ar: "جلسة", en: "Session" },
  user: { ar: "مستخدم", en: "User" },
  task: { ar: "مهمة", en: "Task" },
  tasks: { ar: "مهام", en: "Tasks" },
  project: { ar: "مشروع", en: "Project" },
  skill: { ar: "مهارة", en: "Skill" },
  document: { ar: "مستند", en: "Document" },
  memory: { ar: "ذاكرة", en: "Memory" },
  memory_item: { ar: "ذاكرة", en: "Memory" },
  integration: { ar: "ربط", en: "Integration" },
  device: { ar: "جهاز", en: "Device" },
  budget: { ar: "ميزانية", en: "Budget" },
  conversation: { ar: "محادثة", en: "Conversation" },
  agent_definition: { ar: "تعريف وكيل", en: "Agent definition" },
  invite: { ar: "دعوة", en: "Invite" },
  soc_asset: { ar: "أصل أمني", en: "Security asset" },
  soc_incident: { ar: "حادثة أمنية", en: "Incident" },
};

export function auditActionLabel(lang: string, raw: unknown): string {
  const v = String(raw ?? "");
  const p = ACTIONS[v];
  return p ? (lang === "ar" ? p.ar : p.en) : v;
}

export function auditResourceLabel(lang: string, raw: unknown): string {
  const v = String(raw ?? "");
  const p = RESOURCES[v.toLowerCase()];
  return p ? (lang === "ar" ? p.ar : p.en) : v;
}

/** Shortens a raw uuid for display; the full id stays available via title. */
export function shortId(raw: unknown): string {
  const v = String(raw ?? "");
  return /^[0-9a-f]{8}-[0-9a-f]{4}-/i.test(v) ? v.slice(0, 8) : v;
}

const TOOLS: Record<string, { name: Pair; desc: Pair }> = {
  knowledge_search: {
    name: { ar: "البحث في المعرفة", en: "knowledge_search" },
    desc: { ar: "بحث للقراءة فقط في قاعدة المعرفة والذاكرة", en: "Read-only search over tenant knowledge base and memory" },
  },
  calculator: {
    name: { ar: "الحاسبة", en: "calculator" },
    desc: { ar: "حساب عمليات رياضية بشكل آمن للقراءة فقط", en: "Read-only safe arithmetic evaluator (no exec/eval)" },
  },
  document_reader: {
    name: { ar: "قارئ المستندات", en: "document_reader" },
    desc: { ar: "قراءة بيانات ومقتطفات من مستند مسموح به، للقراءة فقط", en: "Read-only metadata/excerpt lookup for an authorized document" },
  },
  external_notify: {
    name: { ar: "إشعار خارجي", en: "external_notify" },
    desc: { ar: "إرسال إشعار خارجي له أثر جانبي، ويحتاج موافقة", en: "Side-effecting external notification (requires approval)" },
  },
};

export function toolNameLabel(lang: string, raw: unknown): string {
  const v = String(raw ?? "");
  const p = TOOLS[v];
  return p ? (lang === "ar" ? p.name.ar : p.name.en) : v;
}

export function toolDescLabel(lang: string, name: unknown, raw: unknown): string {
  const p = TOOLS[String(name ?? "")];
  return p ? (lang === "ar" ? p.desc.ar : p.desc.en) : String(raw ?? "");
}
