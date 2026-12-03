import React, { useEffect, useState } from "react";
import { apiFetch, friendlyError } from "../api/client";
import { useI18n } from "../i18n/I18nContext";

// Ops 8/9 view: children of a plan with cap and budget rollup. Strings are local (AR/EN) to keep
// translations.ts untouched; the Arabic is plain MSA and needs Ali's wording review.
const STR = {
  en: { title: "Child tasks", none: "No child tasks", slots: "Slots left", budget: "Budget", allocated: "Allocated", spent: "Spent", loading: "Loading…", review: "Review", reviewing: "Reviewing…", score: "Score", pass: "Pass", fail: "Fail", retried: "Retry queued", failedFinal: "Review failed", heuristic: "Heuristic" },
  ar: { title: "المهام الفرعية", none: "لا توجد مهام فرعية", slots: "الخانات المتبقية", budget: "الميزانية", allocated: "المخصص", spent: "المصروف", loading: "جارٍ التحميل…", review: "مراجعة", reviewing: "جارٍ المراجعة…", score: "الدرجة", pass: "ناجح", fail: "راسب", retried: "تمت جدولة إعادة المحاولة", failedFinal: "فشلت المراجعة", heuristic: "تقدير آلي" },
} as const;

export type TreeData = {
  children: { id: string; title: string; status: string; budget_max_usd: number; cost_usd: number }[];
  rollup: { child_count: number; child_cap: number; slots_left: number; budget_usd: number; allocated_usd: number; spent_usd: number };
};

export type ReviewData = { score: number; verdict: "pass" | "fail"; heuristic: boolean; final_state: "passed" | "retry_queued" | "review_failed" };

const REVIEWABLE = ["completed", "failed"];

export function ReviewBadge({ review, lang }: { review: ReviewData; lang: "ar" | "en" }) {
  const s = STR[lang];
  const state = review.final_state === "retry_queued" ? s.retried : review.final_state === "review_failed" ? s.failedFinal : review.verdict === "pass" ? s.pass : s.fail;
  return (
    <span className={`review-badge review-${review.verdict}`} aria-label={`${s.score}: ${review.score}, ${state}`}>
      {review.score} · {state}{review.heuristic ? ` · ${s.heuristic}` : ""}
    </span>
  );
}

export function TaskTreeView({ data, lang, reviews = {}, busy = null, onReview }: {
  data: TreeData; lang: "ar" | "en"; reviews?: Record<string, ReviewData>; busy?: string | null; onReview?: (id: string) => void;
}) {
  const s = STR[lang];
  const r = data.rollup;
  const usd = (n: number) => `$${Number(n).toFixed(2)}`;
  return (
    <section aria-label={s.title} className="task-tree">
      <strong>{s.title}</strong>
      {data.children.length === 0 ? (
        <p className="muted-text">{s.none}</p>
      ) : (
        <>
          <p className="muted-text">
            {r.child_count}/{r.child_cap} · {s.slots}: {r.slots_left} · {s.budget}: {usd(r.budget_usd)} · {s.allocated}: {usd(r.allocated_usd)} · {s.spent}: {usd(r.spent_usd)}
          </p>
          <ul>
            {data.children.map((c) => (
              <li key={c.id} dir="auto">
                {c.title} · {c.status} · {usd(c.budget_max_usd)}
                {reviews[c.id] ? <> <ReviewBadge review={reviews[c.id]} lang={lang} /></> : null}
                {onReview && REVIEWABLE.includes(c.status) && reviews[c.id]?.final_state !== "review_failed" ? (
                  <button type="button" className="btn btn-secondary btn-mini review-btn" disabled={busy === c.id} onClick={() => onReview(c.id)}>
                    {busy === c.id ? s.reviewing : s.review}
                  </button>
                ) : null}
              </li>
            ))}
          </ul>
        </>
      )}
    </section>
  );
}

export function TaskTree({ taskId }: { taskId: string }) {
  const { lang } = useI18n();
  const [data, setData] = useState<TreeData | null>(null);
  const [err, setErr] = useState<string | null>(null);
  const [reviews, setReviews] = useState<Record<string, ReviewData>>({});
  const [busy, setBusy] = useState<string | null>(null);
  const load = () => apiFetch<TreeData>(`/tasks/${taskId}/tree`).then((d) => setData(d));
  const onReview = (id: string) => {
    setBusy(id);
    apiFetch<ReviewData>(`/tasks/${id}/review`, { method: "POST" })
      .then((r) => { setReviews((m) => ({ ...m, [id]: r })); return load(); })
      .catch((e) => setErr(friendlyError(e)))
      .finally(() => setBusy(null));
  };
  useEffect(() => {
    let live = true;
    apiFetch<TreeData>(`/tasks/${taskId}/tree`).then((d) => live && setData(d)).catch((e) => live && setErr(friendlyError(e)));
    return () => { live = false; };
  }, [taskId]);
  if (err) return <p role="alert" className="muted-text">{err}</p>;
  if (!data) return <p className="muted-text">{STR[lang === "ar" ? "ar" : "en"].loading}</p>;
  // a child's own tree resolves to its parent: only show for tasks that own children
  if (data.children.length === 0) return null;
  return <TaskTreeView data={data} lang={lang === "ar" ? "ar" : "en"} reviews={reviews} busy={busy} onReview={onReview} />;
}
