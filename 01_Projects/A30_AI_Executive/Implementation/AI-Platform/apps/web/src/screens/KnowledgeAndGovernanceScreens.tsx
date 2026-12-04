import React, { useEffect, useLayoutEffect, useRef, useState } from "react";
import { auditActionLabel, auditResourceLabel, toolNameLabel, toolDescLabel } from "../i18n/auditLabels";
import { ATTACH_ACCEPT, precheckFile, resolveDocMime } from "../attachments/attachmentsApi";
import { UploadCancelledError, uploadDocumentWithProgress } from "../attachments/uploadWithProgress";
import { ApiClientError, apiFetch, ApiList, friendlyError, newIdempotencyKey } from "../api/client";
import { guardedSubmit, parseBoundedAmount } from "../components/guard";
import { Badge, Button, Card, ConfirmDialog, EmptyState, SkeletonList, StateBanner } from "../components/ui";
import { formatDateTime } from "../i18n/formatTime";
import { statusLabel } from "../i18n/statusLabel";
import { useI18n } from "../i18n/I18nContext";
import { TranslationKey } from "../i18n/translations";
import { ForecastCard } from "../components/ForecastCard";
import { SkillFoundryPanel } from "./SkillFoundryPanel";
import { MemoryBulkDecideBar } from "./MemoryBulkDecideBar";
import { isPinned, setExpiry, setPinned, tomorrowInput } from "./memoryPinExpiry";
import { HealthPanel } from "../admin/HealthPanel";
import { FEATURE_SOON } from "../featureAvailability";
import { SkillRunHistory } from "./SkillRunHistory";
import { UsageChart, DailyPoint, MonthlyPoint } from "../components/UsageChart";

// Memory category badges reuse the same keys as the category <select>; the
// raw backend value stays as the fallback for any new category.
const MEMORY_CATEGORY_KEYS: Record<string, TranslationKey> = {
  fact: "memoryCatFact",
  preference: "memoryCatPreference",
  project_context: "memoryCatProjectContext",
  instruction: "memoryCatInstruction",
  reference: "memoryCatReference",
};

// Phone feedback (Galaxy A30): the pin/expiry/edit/history/delete row per memory item is
// now a three-dots menu, themed with surface tokens so night mode matches. Approve/reject
// for candidates stays inline: that is the primary decision, not overflow.
export function MemoryItemMenu({ items }: { items: { key: string; label: string; danger?: boolean; ariaLabel?: string; onSelect: () => void }[] }) {
  const { t } = useI18n();
  const [open, setOpen] = useState(false);
  const wrapRef = useRef<HTMLDivElement | null>(null);
  const triggerRef = useRef<HTMLButtonElement | null>(null);
  const menuRef = useRef<HTMLDivElement | null>(null);
  const [up, setUp] = useState(false);

  // Near the bottom of the screen (phone bottom nav ~80px) open the menu upward so no row is hidden.
  useLayoutEffect(() => {
    if (!open) { setUp(false); return; }
    const menu = menuRef.current;
    const trigger = triggerRef.current;
    if (!menu || !trigger) return;
    const m = menu.getBoundingClientRect();
    const tr = trigger.getBoundingClientRect();
    if (m.bottom > window.innerHeight - 84 && tr.top - m.height > 8) setUp(true);
  }, [open]);

  useEffect(() => {
    if (!open) return undefined;
    const first = wrapRef.current?.querySelector<HTMLElement>('[role="menuitem"]');
    first?.focus();
    const onDown = (event: MouseEvent | TouchEvent) => {
      if (wrapRef.current && !wrapRef.current.contains(event.target as Node)) setOpen(false);
    };
    const onKey = (event: KeyboardEvent) => {
      if (event.key === "Escape") {
        event.preventDefault(); // the menu owns this Escape; close and refocus the trigger
        setOpen(false);
        triggerRef.current?.focus();
      }
    };
    document.addEventListener("mousedown", onDown);
    document.addEventListener("touchstart", onDown);
    document.addEventListener("keydown", onKey);
    return () => {
      document.removeEventListener("mousedown", onDown);
      document.removeEventListener("touchstart", onDown);
      document.removeEventListener("keydown", onKey);
    };
  }, [open]);

  if (items.length === 0) return null;
  return (
    <div className="mem-more-wrap" ref={wrapRef}>
      <button
        type="button"
        ref={triggerRef}
        className="icon-btn"
        aria-label={t("memoryItemActions")}
        title={t("memoryItemActions")}
        aria-haspopup="menu"
        aria-expanded={open}
        onClick={() => setOpen((v) => !v)}
      >
        ⋯
      </button>
      {open && (
        <div className={up ? "mem-more-menu up" : "mem-more-menu"} role="menu" ref={menuRef}>
          {items.map((it) => (
            <button key={it.key} type="button" role="menuitem" className={it.danger ? "danger" : undefined} aria-label={it.ariaLabel} onClick={() => { setOpen(false); it.onSelect(); }}>
              {it.label}
            </button>
          ))}
        </div>
      )}
    </div>
  );
}

export function MemoryScreen({
  projectId,
  memories,
  onReload,
  loading = false,
}: {
  projectId: string;
  memories: Record<string, unknown>[];
  onReload: () => Promise<void>;
  loading?: boolean;
}) {
  const { t, lang } = useI18n();
  const [subject, setSubject] = useState("");
  const [category, setCategory] = useState("fact");
  const [content, setContent] = useState("");
  const [deleteId, setDeleteId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [filter, setFilter] = useState("");
  const [rejectedNotice, setRejectedNotice] = useState(false);
  const [editId, setEditId] = useState<string | null>(null);
  const [editText, setEditText] = useState("");
  const [expiryId, setExpiryId] = useState<string | null>(null);
  const [expiryDay, setExpiryDay] = useState("");
  const [historyId, setHistoryId] = useState<string | null>(null);
  const [history, setHistory] = useState<Record<string, unknown>[]>([]);

  async function loadHistory(id: string) {
    setError(null);
    try {
      const r = await apiFetch<{ items: Record<string, unknown>[] }>(`/memory/items/${id}/history`);
      setHistory(r.items);
      setHistoryId(id);
    } catch (err) {
      setError(friendlyError(err));
    }
  }

  async function saveEdit() {
    if (!editId || !editText.trim()) return;
    setError(null);
    try {
      await apiFetch(`/memory/items/${editId}/revise`, { method: "POST", body: JSON.stringify({ content: editText.trim() }) });
      setEditId(null);
      setHistoryId(null);
      await onReload();
    } catch (err) {
      setError(friendlyError(err));
    }
  }

  useEffect(() => {
    setEditId(null);
    setHistoryId(null);
    setRejectedNotice(false);
    setSubject("");
    setContent("");
    setDeleteId(null);
    setError(null);
    setFilter("");
  }, [projectId]);

  async function saveMemory() {
    if (!projectId || !subject.trim() || !content.trim()) return;
    setError(null);
    try {
      // Auto-curation decides promote/review/reject server-side; no manual approve call needed.
      setRejectedNotice(false);
      const saved = await apiFetch<{ id: string; status?: string }>("/memory/items", {
        method: "POST",
        headers: { "Idempotency-Key": newIdempotencyKey() },
        body: JSON.stringify({ project_id: projectId, subject: subject.trim(), memory_type: "semantic", category, content: content.trim(), source: "web_ui" }),
      });
      if (saved && saved.status === "rejected") {
        // Server-side curation dropped it (e.g. noise). Keep the draft and say so instead of failing silently.
        setRejectedNotice(true);
        return;
      }
      setSubject("");
      setContent("");
      await onReload();
    } catch (err) {
      setError(friendlyError(err));
    }
  }

  async function handleSave(e: React.FormEvent) {
    e.preventDefault();
    await saveMemory();
  }

  const visibleMemories = [...memories]
    .filter((m) => { const f = filter.trim().toLowerCase(); return !f || String(m.subject).toLowerCase().includes(f) || String(m.content).toLowerCase().includes(f); })
    .sort((a, b) => (a.status === "candidate" ? 0 : 1) - (b.status === "candidate" ? 0 : 1));

  return (
    <div style={{ display: "grid", gap: 12 }}>
      {/* Failure keeps the draft, so the banner's retry re-sends exactly what the user typed. */}
      {error && <StateBanner tone="error" message={error} onRetry={() => void saveMemory()} retryLabel={t("retry")} />}
      {rejectedNotice && <StateBanner tone="info" message={t("memorySaveRejected")} onDismiss={() => setRejectedNotice(false)} dismissLabel={t("dismissBanner")} />}
      {!projectId && <StateBanner tone="info" message={t("selectProjectFirst")} />}
      <Card title={t("navMemory")}>
      <form onSubmit={guardedSubmit("kg:handleSave:1", handleSave)} style={{ display: "flex", gap: 8, flexWrap: "wrap", marginBottom: 16 }}>
        <input className="input" aria-label={t("memorySubjectPlaceholder")} style={{ flex: "1 1 160px" }} value={subject} disabled={!projectId} onChange={(e) => setSubject(e.target.value)} placeholder={t("memorySubjectPlaceholder")} />
        <select className="select" aria-label={t("memoryCategoryLabel")} style={{ flex: "0 0 150px" }} value={category} disabled={!projectId} onChange={(e) => setCategory(e.target.value)}>
          <option value="fact">{t("memoryCatFact")}</option>
          <option value="preference">{t("memoryCatPreference")}</option>
          <option value="project_context">{t("memoryCatProjectContext")}</option>
          <option value="instruction">{t("memoryCatInstruction")}</option>
          <option value="reference">{t("memoryCatReference")}</option>
        </select>
        <input className="input" aria-label={t("memoryContentPlaceholder")} style={{ flex: "2 1 240px" }} value={content} disabled={!projectId} onChange={(e) => setContent(e.target.value)} placeholder={t("memoryContentPlaceholder")} />
        <Button type="submit" disabled={!projectId || !subject.trim() || !content.trim()}>{t("save")}</Button>
      </form>
      <div style={{ display: "flex", gap: 8, alignItems: "center", marginBottom: 10, flexWrap: "wrap" }}>
        <input className="input" aria-label={t("memorySearchPlaceholder")} style={{ flex: "1 1 200px" }} value={filter} onChange={(e) => setFilter(e.target.value)} placeholder={t("memorySearchPlaceholder")} />
        <Badge>{memories.filter((m) => m.status === "candidate").length} {t("memoryCandidatesCount")}</Badge>
        <Badge>{memories.filter((m) => m.status !== "candidate").length} {t("memoryActiveCount")}</Badge>
      </div>
      <MemoryBulkDecideBar candidates={visibleMemories.filter((m) => m.status === "candidate")} onDone={onReload} onError={setError} />
      {memories.length === 0 ? (loading ? <SkeletonList /> : <EmptyState message={t("emptyMemory")} />) : visibleMemories.length === 0 ? <p className="muted-text" role="status">{t("memoryNoMatch")}</p> : visibleMemories.map((m) => (
        <div key={String(m.id)} style={{ display: "flex", flexWrap: "wrap", justifyContent: "space-between", alignItems: "center", gap: 8, padding: 10, borderBottom: "1px solid var(--border-subtle)" }}>
          <div style={{ flex: "1 1 200px", minWidth: 0, overflowWrap: "anywhere" }}>
            <strong dir="auto">{String(m.subject)}</strong>{" "}
            {(m.category || m.memory_type) ? <><Badge>{MEMORY_CATEGORY_KEYS[String(m.category || m.memory_type)] ? t(MEMORY_CATEGORY_KEYS[String(m.category || m.memory_type)]) : String(m.category || m.memory_type)}</Badge>{" "}</> : null}
            <Badge>{m.status === "candidate" ? t("memoryPendingApproval") : t("memoryActiveLabel")}</Badge>
            {m.source === "chat-extraction" && <Badge>{t("memoryFromChat")}</Badge>}
            {isPinned(m) && <Badge>{t("memoryPinnedBadge")}</Badge>}
            {m.expires_at ? <Badge>{t("memoryExpiresOn").replace("{date}", formatDateTime(m.expires_at, lang))}</Badge> : null}
            {(() => { const prov = m.provenance as Record<string, unknown> | undefined; const cur = prov?.auto_curation as Record<string, unknown> | undefined; return cur ? <span title={cur.reason ? `${t("memoryCurationReason")}: ${String(cur.reason)}` : undefined}><Badge>{t("memoryAutoCurated")}: {MEMORY_DECISION_KEYS[String(cur.decision)] ? t(MEMORY_DECISION_KEYS[String(cur.decision)]) : String(cur.decision)}</Badge></span> : null; })()}
            <div style={{ color: "var(--text-secondary)", fontSize: 13 }} dir="auto">{String(m.content)}</div>
          </div>
          <div style={{ display: "flex", flexWrap: "wrap", gap: 6, alignItems: "center" }}>
            {m.status === "candidate" && (
              <>
                <Button onClick={async () => { setError(null); try { await apiFetch(`/memory/items/${m.id}/approve`, { method: "POST", body: JSON.stringify({ decision: "active" }) }); await onReload(); } catch (err) { setError(friendlyError(err)); } }}>{t("approve")}</Button>
                <Button variant="secondary" onClick={async () => { setError(null); try { await apiFetch(`/memory/items/${m.id}/approve`, { method: "POST", body: JSON.stringify({ decision: "rejected" }) }); await onReload(); } catch (err) { setError(friendlyError(err)); } }}>{t("reject")}</Button>
              </>
            )}
            <MemoryItemMenu items={[
              ...(m.status !== "candidate" ? [{ key: "pin", label: isPinned(m) ? t("memoryUnpin") : t("memoryPin"), onSelect: async () => { setError(null); try { await setPinned(String(m.id), !isPinned(m)); await onReload(); } catch (err) { setError(friendlyError(err)); } } }] : []),
              { key: "expiry", label: t("memoryExpiryButton"), onSelect: () => { setExpiryId(expiryId === String(m.id) ? null : String(m.id)); setExpiryDay(""); } },
              { key: "edit", label: t("memoryEdit"), onSelect: () => { setEditId(String(m.id)); setEditText(String(m.content)); } },
              { key: "history", label: historyId === String(m.id) ? t("memoryHideHistory") : t("memoryHistory"), onSelect: () => (historyId === String(m.id) ? setHistoryId(null) : void loadHistory(String(m.id))) },
              { key: "delete", label: t("delete"), danger: true, ariaLabel: `${t("delete")}: ${String(m.content).slice(0, 60)}`, onSelect: () => setDeleteId(String(m.id)) },
            ]} />
          </div>
          {expiryId === String(m.id) && (
            <form style={{ flex: "1 1 100%", display: "flex", gap: 6, flexWrap: "wrap", alignItems: "center" }} onSubmit={guardedSubmit("kg:memory-expiry", async (e) => { e.preventDefault(); setError(null); try { await setExpiry(String(m.id), expiryDay); setExpiryId(null); await onReload(); } catch (err) { setError(friendlyError(err)); } })}>
              <input className="input" type="date" dir="ltr" aria-label={t("memoryExpiryButton")} min={tomorrowInput()} value={expiryDay} onChange={(e) => setExpiryDay(e.target.value)} style={{ flex: "0 1 180px" }} />
              <Button type="submit" disabled={!expiryDay}>{t("save")}</Button>
              {m.expires_at ? <Button type="button" variant="secondary" onClick={async () => { setError(null); try { await setExpiry(String(m.id), null); setExpiryId(null); await onReload(); } catch (err) { setError(friendlyError(err)); } }}>{t("memoryExpiryClear")}</Button> : null}
              <Button type="button" variant="secondary" onClick={() => setExpiryId(null)}>{t("cancel")}</Button>
            </form>
          )}
          {editId === String(m.id) && (
            <form style={{ flex: "1 1 100%", display: "grid", gap: 6 }} onSubmit={guardedSubmit("kg:memory-revise", async (e) => { e.preventDefault(); await saveEdit(); })}>
              <textarea className="input" dir="auto" aria-label={t("memoryContentPlaceholder")} value={editText} onChange={(e) => setEditText(e.target.value)} rows={3} />
              <span className="muted-text">{t("memoryEditHint")}</span>
              <div style={{ display: "flex", gap: 6 }}>
                <Button type="submit" disabled={!editText.trim() || editText.trim() === String(m.content)}>{t("save")}</Button>
                <Button type="button" variant="secondary" onClick={() => setEditId(null)}>{t("cancel")}</Button>
              </div>
            </form>
          )}
          {historyId === String(m.id) && (
            <div style={{ flex: "1 1 100%" }} role="region" aria-label={t("memoryHistoryTitle")}>
              <strong>{t("memoryHistoryTitle")}</strong>
              <ol style={{ margin: "6px 0 0", paddingInlineStart: 20 }}>
                {history.map((v) => (
                  <li key={String(v.id)} style={{ marginBottom: 6 }}>
                    <Badge>{v.is_current ? t("memoryVersionCurrent") : t("memoryVersionOld")}</Badge>{" "}
                    <span className="muted-text">{formatDateTime(v.created_at, lang)}</span>
                    <div dir="auto" style={{ color: "var(--text-secondary)", fontSize: 13 }}>{String(v.content)}</div>
                  </li>
                ))}
              </ol>
            </div>
          )}
        </div>
      ))}
      <ConfirmDialog
        open={deleteId !== null}
        title={t("confirmSensitiveTitle")}
        message={t("confirmDeleteMsg")}
        confirmLabel={t("confirm")}
        cancelLabel={t("cancel")}
        onCancel={() => setDeleteId(null)}
        onConfirm={async () => {
          if (deleteId) {
            setError(null);
            try {
              await apiFetch(`/memory/items/${deleteId}`, { method: "DELETE" });
              await onReload();
            } catch (err) {
              setError(friendlyError(err));
            } finally {
              setDeleteId(null);
            }
          }
        }}
      />
      </Card>
    </div>
  );
}

const DOC_STATUS_KEYS: Record<string, TranslationKey> = {
  indexed: "docStatusIndexed", processing: "docStatusProcessing", failed: "docStatusFailed", queued: "docStatusQueued", uploaded: "docStatusQueued",
};

export function KnowledgeScreen({
  projectId,
  documents,
  onReload,
  loading = false,
}: {
  projectId: string;
  documents: Record<string, unknown>[];
  onReload: () => Promise<void>;
  loading?: boolean;
}) {
  const { t } = useI18n();
  const fileInputRef = useRef<HTMLInputElement | null>(null);
  const [query, setQuery] = useState("");
  const [results, setResults] = useState<Record<string, unknown>[]>([]);
  const [deleteDocId, setDeleteDocId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  // The action behind the latest failure, so the error banner's retry re-runs it:
  // the failed upload's File (no re-picking) or the failed search (query is kept).
  const [failedUpload, setFailedUpload] = useState<File | null>(null);
  const [searchFailed, setSearchFailed] = useState(false);
  // W28: live upload progress + a cancel handle for the in-flight upload.
  const [uploadProgress, setUploadProgress] = useState<{ name: string; pct: number } | null>(null);
  const uploadCancelRef = useRef<(() => void) | null>(null);

  useEffect(() => {
    setResults([]);
    setQuery("");
    setDeleteDocId(null);
    setError(null);
    setFailedUpload(null);
    setSearchFailed(false);
    uploadCancelRef.current?.();
    setUploadProgress(null);
  }, [projectId]);

  async function uploadFile(file: File) {
    if (!projectId) return;
    setError(null);
    // Same checks as the chat attachment path: supported type (extension
    // fallback for empty browser MIME), not empty, within the 20 MB cap.
    if (!resolveDocMime(file)) {
      setFailedUpload(null);
      setError(t("attachmentUnsupported"));
      return;
    }
    const precheck = precheckFile(file, "document");
    if (precheck) {
      setFailedUpload(null);
      setError(t(precheck === "empty" ? "attachmentEmpty" : "attachmentTooLarge"));
      return;
    }
    try {
      setUploadProgress({ name: file.name, pct: 0 });
      const handle = uploadDocumentWithProgress(projectId, file, resolveDocMime(file) || file.type || "text/plain", (pct) => setUploadProgress({ name: file.name, pct }));
      uploadCancelRef.current = handle.cancel;
      await handle.promise;
      uploadCancelRef.current = null;
      setUploadProgress(null);
      setFailedUpload(null);
      setSearchFailed(false);
      await onReload();
    } catch (err) {
      uploadCancelRef.current = null;
      setUploadProgress(null);
      if (err instanceof UploadCancelledError) return; // user cancelled: no error banner, no failedUpload retry
      setFailedUpload(file);
      setSearchFailed(false);
      setError(friendlyError(err));
    }
  }

  async function handleFileUpload(e: React.ChangeEvent<HTMLInputElement>) {
    const input = e.target;
    const file = input.files?.[0];
    if (!file || !projectId) return;
    // Reset so picking the same file again (after a failure or a delete) fires onChange.
    input.value = "";
    await uploadFile(file);
  }

  async function runSearch() {
    if (!projectId) return;
    setError(null);
    try {
      const res = await apiFetch<ApiList>(`/knowledge/search?query=${encodeURIComponent(query)}&project_id=${encodeURIComponent(projectId)}`);
      setResults(res.items);
      setSearchFailed(false);
    } catch (err) {
      // The query text stays in the input, so retry re-runs the same search.
      setSearchFailed(true);
      setFailedUpload(null);
      setError(friendlyError(err));
    }
  }

  async function handleSearch(e: React.FormEvent) {
    e.preventDefault();
    await runSearch();
  }

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
      {error && <StateBanner tone="error" message={error} onRetry={failedUpload ? () => void uploadFile(failedUpload) : searchFailed ? () => void runSearch() : undefined} retryLabel={failedUpload || searchFailed ? t("retry") : undefined} />}
      {!projectId && <StateBanner tone="info" message={t("selectProjectFirst")} />}
      <Card title={t("navKnowledge")}>
        <div style={{ marginBottom: 14 }}>
          <label style={{ display: "block", marginBottom: 6 }}>{t("uploadDocTitle")}</label>
          <input ref={fileInputRef} className="sr-only" tabIndex={-1} type="file" aria-label={t("uploadDocTitle")} accept={ATTACH_ACCEPT} onChange={handleFileUpload} disabled={!projectId} />
          <Button type="button" variant="secondary" disabled={!projectId} onClick={() => fileInputRef.current?.click()}>{t("chooseFileBtn")}</Button>
          <p className="muted-text small" dir="auto" style={{ marginTop: 6 }}>{t("uploadDocFormats")}</p>
          {uploadProgress && (
            <div role="status" style={{ display: "flex", alignItems: "center", gap: 8, marginTop: 8 }}>
              <span dir="auto">{t("uploadingFile").replace("{name}", uploadProgress.name)}</span>
              <progress value={uploadProgress.pct} max={100} style={{ flex: "1 1 120px" }} />
              <span>{uploadProgress.pct}%</span>
              <Button type="button" variant="secondary" className="btn-mini" onClick={() => uploadCancelRef.current?.()}>{t("cancel")}</Button>
            </div>
          )}
        </div>
        <form onSubmit={guardedSubmit("kg:handleSearch:2", handleSearch)} style={{ display: "flex", gap: 8, marginBottom: 14 }}>
          <input className="input" aria-label={t("search")} value={query} onChange={(e) => setQuery(e.target.value)} placeholder={t("search")} disabled={!projectId} />
          <Button type="submit" disabled={!projectId}>{t("search")}</Button>
        </form>
        {results.map((r, idx) => (
          // Prefer a stable id so re-ordered results do not remount; index is only a last resort.
          <div key={String(r.document_id ?? r.id ?? r.filename ?? r.subject ?? idx)} style={{ background: "var(--bg-elevated)", padding: 10, borderRadius: 8, marginBottom: 8 }}>
            <Badge>{String(r.source_type) === "document" ? t("sourceDoc") : String(r.source_type) === "memory" ? t("sourceMemory") : String(r.source_type)}</Badge> <Badge tone="warning">{t("untrustedBadge")}</Badge>
            <strong style={{ marginInlineStart: 8 }} dir="auto">{String(r.filename || r.subject || "")}</strong>
            <div style={{ color: "var(--text-secondary)", fontSize: 13 }} dir="auto">{String(r.snippet)}</div>
          </div>
        ))}
        {documents.length === 0 && loading && <SkeletonList />}
        {documents.length === 0 && !loading && <EmptyState message={t("emptyDocuments")} actionLabel={t("chooseFileBtn")} actionDisabled={!projectId} onAction={() => fileInputRef.current?.click()} />}
        {documents.map((d) => (
          <div key={String(d.id)} style={{ display: "flex", flexWrap: "wrap", justifyContent: "space-between", alignItems: "center", gap: 8, padding: 10, borderBottom: "1px solid var(--border-subtle)" }}>
            <span style={{ minWidth: 0, overflowWrap: "anywhere" }}><strong dir="auto">{String(d.filename)}</strong> — <Badge>{DOC_STATUS_KEYS[String(d.status)] ? t(DOC_STATUS_KEYS[String(d.status)]) : statusLabel(t, d.status)} (<bdi dir="ltr">{String(d.progress_pct ?? 0)}%</bdi>)</Badge></span>
            <Button variant="danger" aria-label={`${t("delete")}: ${String(d.filename)}`} onClick={() => setDeleteDocId(String(d.id))}>{t("delete")}</Button>
          </div>
        ))}
      </Card>
      <ConfirmDialog
        open={deleteDocId !== null}
        title={t("confirmSensitiveTitle")}
        message={t("confirmDeleteMsg")}
        confirmLabel={t("confirm")}
        cancelLabel={t("cancel")}
        onCancel={() => setDeleteDocId(null)}
        onConfirm={async () => {
          if (deleteDocId) {
            setError(null);
            try {
              await apiFetch(`/documents/${deleteDocId}`, { method: "DELETE" });
              await onReload();
            } catch (err) {
              setError(friendlyError(err));
            } finally {
              setDeleteDocId(null);
            }
          }
        }}
      />
    </div>
  );
}

import { RISK_KEYS } from "./riskKeys";
export { RISK_KEYS };
// Audit outcomes arrive in English from the backend; localize the known ones.
const AUDIT_OUTCOME_KEYS: Record<string, TranslationKey> = { success: "outcomeSuccess", failure: "outcomeFailure", failed: "outcomeFailure", denied: "outcomeDenied" };
// Auto-curation decisions arrive in English from the backend; localize the known ones.
const MEMORY_DECISION_KEYS: Record<string, TranslationKey> = { promote: "memoryDecisionPromote", review: "memoryDecisionReview", reject: "memoryDecisionReject" };
const APPROVAL_STATUS_KEYS: Record<string, TranslationKey> = { pending: "approvalStatusPending", approved: "approvalStatusApproved", rejected: "approvalStatusRejected" };
const SKILL_STATUS_KEYS: Record<string, TranslationKey> = { approved: "skillStatusApproved", pending: "skillStatusPending", rejected: "skillStatusRejected", draft: "skillStatusDraft" };

export function ToolsAndApprovalsScreen({
  tools,
  approvals,
  onReload,
}: {
  tools: Record<string, unknown>[];
  approvals: Record<string, unknown>[];
  onReload: () => Promise<void>;
}) {
  const { t, lang } = useI18n();
  const [pendingAction, setPendingAction] = useState<{ id: string; decision: "approved" | "rejected" } | null>(null);
  const [decisionError, setDecisionError] = useState<string | null>(null);
  // P08: client-side status filter (the list is already loaded) and bulk decide.
  const [filter, setFilter] = useState<"all" | "pending" | "decided">("all");
  const [selected, setSelected] = useState<string[]>([]);
  const [bulkDecision, setBulkDecision] = useState<"approved" | "rejected" | null>(null);
  const [bulkResults, setBulkResults] = useState<{ id: string; label: string; ok: boolean; error?: string }[]>([]);
  const visible = approvals.filter((a) => (filter === "all" ? true : filter === "pending" ? a.status === "pending" : a.status !== "pending"));
  const visiblePendingIds = visible.filter((a) => a.status === "pending").map((a) => String(a.id));
  const selectedVisible = selected.filter((id) => visiblePendingIds.includes(id));

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
      {decisionError && <StateBanner tone="error" message={decisionError} />}
      <Card title={t("kpiApprovals")}>
        <div role="group" aria-label={t("approvalFilterLabel")} style={{ display: "flex", flexWrap: "wrap", gap: 8, marginBottom: 8 }}>
          {(["all", "pending", "decided"] as const).map((f) => (
            <button
              key={f}
              type="button"
              className={`btn btn-mini ${filter === f ? "btn-primary" : "btn-secondary"}`}
              style={{ minWidth: 44 }}
              aria-pressed={filter === f}
              onClick={() => { setFilter(f); setSelected([]); }}
            >
              {t(f === "all" ? "approvalFilterAll" : f === "pending" ? "approvalFilterPending" : "approvalFilterDecided")}
            </button>
          ))}
        </div>
        {visiblePendingIds.length > 0 && (
          <div style={{ display: "flex", flexWrap: "wrap", alignItems: "center", gap: 8, marginBottom: 8 }}>
            <label className="hit44" style={{ display: "flex", alignItems: "center", gap: 6 }}>
              <input
                type="checkbox"
                checked={selectedVisible.length === visiblePendingIds.length}
                onChange={(e) => setSelected(e.target.checked ? visiblePendingIds : [])}
              />
              {t("approvalSelectAll")}
            </label>
            <span className="muted-text" aria-live="polite">{t("approvalSelectedCount")} {selectedVisible.length}</span>
            <Button className="btn btn-primary btn-mini" disabled={selectedVisible.length === 0} onClick={() => setBulkDecision("approved")}>{t("approvalBulkApprove")}</Button>
            <Button variant="danger" className="btn btn-mini" disabled={selectedVisible.length === 0} onClick={() => setBulkDecision("rejected")}>{t("approvalBulkReject")}</Button>
          </div>
        )}
        {bulkResults.length > 0 && (
          <ul aria-live="polite" style={{ margin: "0 0 8px", paddingInlineStart: 18 }}>
            {bulkResults.map((r) => (
              <li key={r.id} style={{ color: r.ok ? "var(--success)" : "var(--danger)" }} dir="auto">
                {r.label}: {r.ok ? t("approvalBulkResultOk") : `${t("approvalBulkResultFail")}${r.error ? ` (${r.error})` : ""}`}
              </li>
            ))}
          </ul>
        )}
        {approvals.length === 0 ? <EmptyState message={t("noPendingApprovals")} /> : visible.length === 0 ? <EmptyState message={t("noApprovalsForFilter")} /> : visible.map((a) => (
          <div key={String(a.id)} style={{ display: "flex", flexWrap: "wrap", justifyContent: "space-between", alignItems: "center", gap: 8, padding: 10, borderBottom: "1px solid var(--border-subtle)" }}>
            <div>
              {a.status === "pending" && (
                <label className="hit44" style={{ marginInlineEnd: 8 }}>
                  <input
                    type="checkbox"
                    aria-label={`${t("approvalSelectRow")}: ${String(a.action_type)}`}
                    checked={selected.includes(String(a.id))}
                    onChange={(e) => setSelected((cur) => (e.target.checked ? [...cur, String(a.id)] : cur.filter((x) => x !== String(a.id))))}
                  />
                </label>
              )}
              <strong dir="auto">{String(a.action_type)}</strong> <Badge tone="warning">{RISK_KEYS[String(a.risk_level)] ? t(RISK_KEYS[String(a.risk_level)]) : String(a.risk_level)}</Badge> <Badge>{APPROVAL_STATUS_KEYS[String(a.status)] ? t(APPROVAL_STATUS_KEYS[String(a.status)]) : statusLabel(t, a.status)}</Badge>
            </div>
            {a.status === "pending" && (
              <div style={{ display: "flex", gap: 8 }}>
                <Button aria-label={`${t("approve")}: ${String(a.action_type)}`} onClick={() => setPendingAction({ id: String(a.id), decision: "approved" })}>{t("approve")}</Button>
                <Button variant="danger" aria-label={`${t("reject")}: ${String(a.action_type)}`} onClick={() => setPendingAction({ id: String(a.id), decision: "rejected" })}>{t("reject")}</Button>
              </div>
            )}
          </div>
        ))}
      </Card>
      <Card title={t("navToolsApprovals")}>
        {tools.length === 0 && <p className="muted-text">{t("emptyTools")}</p>}
        <div className="grid-cards">
          {tools.map((tl) => (
            <div key={String(tl.name)} style={{ background: "var(--bg-elevated)", padding: 12, borderRadius: 8 }}>
              <strong dir="auto">{toolNameLabel(lang, tl.name)}</strong>{lang === "ar" && toolNameLabel(lang, tl.name) !== String(tl.name) ? <> <code dir="ltr" className="muted-text small">{String(tl.name)}</code></> : null}{" "}
              <Badge tone={tl.side_effect ? "danger" : "success"}>{tl.side_effect ? t("toolSideEffect") : t("toolReadOnly")}</Badge>
              <p style={{ fontSize: 13, color: "var(--text-secondary)" }} dir="auto">{toolDescLabel(lang, tl.name, tl.description)}</p>
            </div>
          ))}
        </div>
      </Card>
      <ConfirmDialog
        open={bulkDecision !== null}
        title={t("confirmSensitiveTitle")}
        message={t("approvalBulkConfirmMsg")}
        confirmLabel={t("confirm")}
        cancelLabel={t("cancel")}
        onCancel={() => setBulkDecision(null)}
        onConfirm={async () => {
          if (!bulkDecision) return;
          const decision = bulkDecision;
          const ids = selectedVisible;
          setBulkDecision(null);
          setDecisionError(null);
          const results: { id: string; label: string; ok: boolean; error?: string }[] = [];
          // One call per item to the existing decision endpoint; a failure never stops the rest.
          for (const id of ids) {
            const row = approvals.find((x) => String(x.id) === id);
            const label = String(row?.action_type ?? id);
            try {
              await apiFetch(`/approvals/${id}/decision`, { method: "POST", body: JSON.stringify({ decision, reason: decision }) });
              results.push({ id, label, ok: true });
            } catch (err) {
              results.push({ id, label, ok: false, error: friendlyError(err) });
            }
          }
          setBulkResults(results);
          setSelected([]);
          await onReload();
        }}
      />
      <ConfirmDialog
        open={pendingAction !== null}
        title={t("confirmSensitiveTitle")}
        message={t("confirmApprovalMsg")}
        confirmLabel={t("confirm")}
        cancelLabel={t("cancel")}
        onCancel={() => setPendingAction(null)}
        onConfirm={async () => {
          if (pendingAction) {
            setDecisionError(null);
            try {
              await apiFetch(`/approvals/${pendingAction.id}/decision`, {
                method: "POST",
                body: JSON.stringify({ decision: pendingAction.decision, reason: pendingAction.decision }),
              });
              await onReload();
            } catch (err) {
              setDecisionError(friendlyError(err));
            } finally {
              setPendingAction(null);
            }
          }
        }}
      />
    </div>
  );
}

// Known system notifications arrive in English from the backend; show them in the UI language.
export function localizedNotification(n: Record<string, unknown>, t: (key: TranslationKey) => string): { title: string; body: string } {
  let kind = "";
  try {
    const raw = n.payload;
    const payload = typeof raw === "string" ? JSON.parse(raw) : (raw as Record<string, unknown> | null);
    kind = String(payload?.kind || "");
  } catch {
    kind = "";
  }
  if (String(n.notification_type) === "gmail_token_maintenance") {
    if (kind === "expiry_warning") return { title: t("notifGmailExpiringTitle"), body: t("notifGmailExpiringBody") };
    if (kind === "refresh_failed") return { title: t("notifGmailReauthTitle"), body: t("notifGmailReauthBody") };
  }
  return { title: String(n.title ?? ""), body: String(n.body ?? "") };
}

export function BudgetsUsageScreen({
  budget,
  usage,
  onReload,
}: {
  budget: Record<string, unknown> | null;
  usage: Record<string, unknown>[];
  onReload: () => Promise<void>;
}) {
  const { t } = useI18n();
  const [daily, setDaily] = useState(String(budget?.daily_limit_usd ?? "10"));
  const [monthly, setMonthly] = useState(String(budget?.monthly_limit_usd ?? "200"));
  // The budget arrives after first render and changes after a save; keep the inputs in sync so the
  // form never shows (or saves) the 10/200 fallback over the real limits.
  const budgetDaily = budget?.daily_limit_usd;
  const budgetMonthly = budget?.monthly_limit_usd;
  useEffect(() => {
    if (budgetDaily !== undefined && budgetDaily !== null) setDaily(String(budgetDaily));
    if (budgetMonthly !== undefined && budgetMonthly !== null) setMonthly(String(budgetMonthly));
  }, [budgetDaily, budgetMonthly]);
  const [budgetSaved, setBudgetSaved] = useState(false);
  const purposeKeys: Record<string, TranslationKey> = {
    chat_reply: "purposeChatReply",
    chat_title: "purposeChatTitle",
    chat_search: "purposeChatSearch",
    memory_extraction: "purposeMemoryExtraction",
    task_run: "purposeTaskRun",
  };
  const purposeLabel = (key: string) => (purposeKeys[key] ? t(purposeKeys[key]) : key);

  const [budgetError, setBudgetError] = useState<string | null>(null);
  // P18: spend series from the existing usage counters; a failed load just hides the chart.
  const [series, setSeries] = useState<{ daily: DailyPoint[]; monthly: MonthlyPoint[] } | null>(null);
  useEffect(() => {
    let live = true;
    apiFetch<{ daily: DailyPoint[]; monthly: MonthlyPoint[] }>("/usage/series")
      .then((d) => { if (live && d && Array.isArray(d.daily) && Array.isArray(d.monthly)) setSeries(d); })
      .catch(() => { if (live) setSeries(null); });
    return () => { live = false; };
  }, [usage.length, budgetDaily, budgetMonthly]);

  async function handleSave(e: React.FormEvent) {
    e.preventDefault();
    setBudgetError(null);
    setBudgetSaved(false);
    const d = parseBoundedAmount(daily, 100000);
    const m = parseBoundedAmount(monthly, 1000000);
    if (d === null || m === null) {
      setBudgetError(t("budgetInvalid"));
      return;
    }
    if (d > m) {
      setBudgetError(t("budgetDailyAboveMonthly"));
      return;
    }
    try {
      await apiFetch("/budgets", {
        method: "PUT",
        body: JSON.stringify({ daily_limit_usd: d, monthly_limit_usd: m }),
      });
      await onReload();
      setBudgetSaved(true);
    } catch (err) {
      setBudgetError(friendlyError(err));
    }
  }

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
      <Card title={t("navBudgets")}>
        {budgetError && <StateBanner tone="error" message={budgetError} />}
        {budgetSaved && !budgetError && <StateBanner tone="success" message={t("budgetSaved")} />}
        <form onSubmit={guardedSubmit("kg:handleSave:3", handleSave)} style={{ display: "flex", gap: 8, flexWrap: "wrap", marginBottom: 14 }}>
          <label style={{ flex: "1 1 160px" }}>
            <span>{t("dailyLimit")}</span>
            <input className="input" dir="ltr" type="number" inputMode="decimal" min={0} max={100000} step="0.1" required value={daily} onChange={(e) => setDaily(e.target.value)} />
          </label>
          <label style={{ flex: "1 1 160px" }}>
            <span>{t("monthlyLimit")}</span>
            <input className="input" dir="ltr" type="number" inputMode="decimal" min={0} max={1000000} step="0.1" required value={monthly} onChange={(e) => setMonthly(e.target.value)} />
          </label>
          <div style={{ alignSelf: "flex-end" }}><Button type="submit">{t("save")}</Button></div>
        </form>
        <ForecastCard reloadKey={usage.length} />
        {series && <UsageChart daily={series.daily} monthly={series.monthly} />}
        <div className="table-wrap" hidden={usage.length === 0}>
          <table className="data-table">
            <thead><tr><th scope="col">{t("usagePurpose")}</th><th scope="col">{t("usageColModel")}</th><th scope="col">{t("usageColTokens")}</th><th scope="col">{t("usageColCost")}</th></tr></thead>
            <tbody>
              {usage.map((u) => (
                <tr key={String(u.id)}>
                  <td data-label={t("usagePurpose")}>
                    <strong>{purposeLabel(String(u.purpose || "task_run"))}</strong>
                    {String(u.purpose || "task_run") === "task_run" && u.agent_key ? <span className="usage-sub"> · {String(u.agent_key)}</span> : null}
                  </td>
                  <td data-label={t("usageColModel")}><bdi dir="ltr">{String(u.provider)} / {String(u.model)}</bdi></td>
                  <td data-label={t("usageColTokens")}><bdi dir="ltr">{String(u.tokens_in)} / {String(u.tokens_out)}</bdi></td>
                  <td data-label={t("usageColCost")}><bdi dir="ltr">${String(u.cost_usd)}</bdi></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        {usage.length === 0 && <p className="muted-text">{t("emptyUsage")}</p>}
      </Card>
    </div>
  );
}

import { IntegrationsPanel } from "../integrations/IntegrationsPanel";
import { DevicePairingControls, usePairingStatus } from "../devices/DevicePairing";
import { DeviceCommandsPanel, deviceSetKey } from "./DeviceCommandsPanel";
import { SkillFoundryPanel as SkillVersionsPanel } from "../foundry/SkillFoundryPanel";

export function AuditAndAdminScreens({
  mode,
  audits,
  notifications,
  devices,
  integrations,
  skills,
  me,
  onReload,
}: {
  mode: "audit" | "notifications" | "admin" | "account" | "preferences";
  audits: Record<string, unknown>[];
  notifications: Record<string, unknown>[];
  devices: Record<string, unknown>[];
  integrations: Record<string, unknown>[];
  skills: Record<string, unknown>[];
  me: Record<string, unknown> | null;
  onReload: () => Promise<void>;
}) {
  const { t, lang, setLang, theme, setTheme } = useI18n();
  const [deviceName, setDeviceName] = useState("");
  const [deviceModel, setDeviceModel] = useState("SM-A305F");
  const [invites, setInvites] = useState<Record<string, unknown>[]>([]);
  const [inviteNote, setInviteNote] = useState("");
  const [inviteMaxUses, setInviteMaxUses] = useState(1);
  const [freshCode, setFreshCode] = useState<string | null>(null);
  const [inviteError, setInviteError] = useState<string | null>(null);
  const [inviteForbidden, setInviteForbidden] = useState(false);
  const [revokeInviteId, setRevokeInviteId] = useState<string | null>(null);
  const [actionError, setActionError] = useState<string | null>(null);
  const pairing = usePairingStatus(devices.length, mode === "admin");

  useEffect(() => {
    if (mode !== "admin") return;
    apiFetch<{ items: Record<string, unknown>[] }>("/admin/invites")
      .then((r) => setInvites(r.items))
      .catch((err) => {
        setInvites([]);
        if (err instanceof ApiClientError && err.status === 403) setInviteForbidden(true);
        else setInviteError(friendlyError(err));
      });
  }, [mode]);

  if (mode === "audit") {
    return (
      <Card title={t("navAudit")}>
        <div className="table-wrap" hidden={audits.length === 0}>
          <table className="data-table">
            <thead><tr><th scope="col">{t("auditColAction")}</th><th scope="col">{t("auditColResource")}</th><th scope="col">{t("auditColOutcome")}</th><th scope="col">{t("auditColTime")}</th></tr></thead>
            <tbody>
              {audits.map((a) => (
                <tr key={String(a.id)}>
                  <td data-label={t("auditColAction")} dir="auto">{auditActionLabel(lang, a.action)}</td>
                  <td data-label={t("auditColResource")} dir="auto">{auditResourceLabel(lang, a.resource_type)}</td>
                  <td data-label={t("auditColOutcome")}><Badge>{AUDIT_OUTCOME_KEYS[String(a.outcome)] ? t(AUDIT_OUTCOME_KEYS[String(a.outcome)]) : String(a.outcome)}</Badge></td>
                  <td data-label={t("auditColTime")} dir={lang === "ar" ? "rtl" : "ltr"}>{formatDateTime(a.occurred_at, lang)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        {audits.length === 0 && <p className="muted-text">{t("emptyAudit")}</p>}
      </Card>
    );
  }

  if (mode === "notifications") {
    return (
      <Card title={t("navNotifications")}>
        {actionError && <StateBanner tone="error" message={actionError} />}
        {notifications.length === 0 ? <EmptyState message={t("emptyNotifications")} /> : notifications.map((n) => (
          <div key={String(n.id)} className={`notif-row${n.read_at ? "" : " notif-unread"}`}>
            <div className="notif-text">
              {/* Unread state was visual-only (row highlight); announce it. */}
              {!n.read_at && <span className="sr-only">{t("unreadNotifSr")}</span>}
              {(() => {
                const loc = localizedNotification(n, t);
                return (
                  <>
                    <p className="notif-title" dir="auto">{loc.title}</p>
                    {loc.body ? <p className="notif-body" dir="auto">{loc.body}</p> : null}
                  </>
                );
              })()}
            </div>
            {!n.read_at && (
              <Button variant="secondary" onClick={async () => { setActionError(null); try { await apiFetch(`/notifications/${n.id}/read`, { method: "POST" }); await onReload(); } catch (err) { setActionError(friendlyError(err)); } }}>
                {t("markRead")}
              </Button>
            )}
          </div>
        ))}
      </Card>
    );
  }

  if (mode === "admin") {
    return (
      <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
        {actionError && <StateBanner tone="error" message={actionError} />}
        <HealthPanel />
        <Card title={t("enrollDevice")}>
          <form
            onSubmit={guardedSubmit("kg:device-enroll", async (e) => {
              e.preventDefault();
              if (!deviceName.trim()) return;
              setActionError(null);
              try {
                await apiFetch("/devices/enroll", {
                  method: "POST",
                  body: JSON.stringify({ platform: "android", device_name: deviceName.trim(), model: deviceModel, os_version: "11" }),
                });
                setDeviceName("");
                setDeviceModel("");
                await onReload();
              } catch (err) {
                setActionError(friendlyError(err));
              }
            })}
            style={{ display: "flex", gap: 8, flexWrap: "wrap", marginBottom: 12 }}
          >
            <input className="input" required style={{ flex: "1 1 180px" }} aria-label={t("deviceName")} value={deviceName} onChange={(e) => setDeviceName(e.target.value)} placeholder={t("deviceName")} />
            <input className="input" style={{ flex: "1 1 140px" }} aria-label={t("deviceModel")} value={deviceModel} onChange={(e) => setDeviceModel(e.target.value)} placeholder={t("deviceModel")} />
            <Button type="submit">{t("create")}</Button>
          </form>
          {devices.length === 0 && <p className="muted-text">{t("emptyDevices")}</p>}
          {devices.map((d) => (
            <div key={String(d.id)} style={{ padding: 8, borderBottom: "1px solid var(--border-subtle)" }}>
              <strong dir="auto">{String(d.device_name)}</strong> ({String(d.model)} / {String(d.platform)})
              <DevicePairingControls device={d} pairing={pairing.state[String(d.id)]} onChanged={async () => { await onReload(); await pairing.refresh(); }} />
            </div>
          ))}
        </Card>
        <DeviceCommandsPanel refreshKey={deviceSetKey(devices)} soon={FEATURE_SOON.deviceCommands} />
        <Card title={t("inviteCodesTitle")}>
          {inviteForbidden && <p className="muted-text" role="status">{t("inviteOwnerOnly")}</p>}
          {inviteError && <StateBanner tone="error" message={inviteError} />}
          {freshCode && (
            <StateBanner tone="info" message={`${t("inviteCodeShownOnce")}: ${freshCode}`} />
          )}
          {freshCode && (
            <StateBanner tone="info" message={`${t("inviteShareLink")}: ${window.location.origin}/?invite=${encodeURIComponent(freshCode)}`} />
          )}
          {!inviteForbidden && <form
            onSubmit={guardedSubmit("kg:invite-create", async (e) => {
              e.preventDefault();
              setInviteError(null);
              try {
                const r = await apiFetch<{ code: string }>("/admin/invites", {
                  method: "POST",
                  body: JSON.stringify({ max_uses: inviteMaxUses, note: inviteNote.trim() }),
                });
                setFreshCode(r.code);
                setInviteNote("");
                const list = await apiFetch<{ items: Record<string, unknown>[] }>("/admin/invites");
                setInvites(list.items);
              } catch (err) {
                setInviteError(friendlyError(err));
              }
            })}
            style={{ display: "flex", gap: 8, flexWrap: "wrap", marginBottom: 12 }}
          >
            <input className="input" aria-label={t("inviteNotePlaceholder")} style={{ flex: "1 1 180px" }} value={inviteNote} onChange={(e) => setInviteNote(e.target.value)} placeholder={t("inviteNotePlaceholder")} />
            <input className="input" aria-label={t("inviteMaxUses")} style={{ flex: "0 0 110px" }} type="number" min={1} max={100} value={inviteMaxUses} onChange={(e) => setInviteMaxUses(Math.min(100, Math.max(1, Number(e.target.value) || 1)))} placeholder={t("inviteMaxUses")} />
            <Button type="submit">{t("create")}</Button>
          </form>}
          {inviteForbidden ? null : invites.length === 0 ? <p className="muted-text">{t("emptyInvites")}</p> : invites.map((inv) => (
            <div key={String(inv.id)} style={{ display: "flex", flexWrap: "wrap", justifyContent: "space-between", alignItems: "center", gap: 8, padding: 10, borderBottom: "1px solid var(--border-subtle)" }}>
              <div style={{ minWidth: 0, overflowWrap: "anywhere" }}>
                <strong dir="auto">{String(inv.note || "-")}</strong>{" "}
                <Badge>{String(inv.uses)}/{String(inv.max_uses)}</Badge>{" "}
                {inv.status === "expired" ? <Badge>{t("inviteExpired")}</Badge> : inv.status === "used_up" ? <Badge>{t("inviteUsedUp")}</Badge> : inv.revoked_at ? <Badge>{t("inviteRevoked")}</Badge> : <Badge>{t("inviteActiveLabel")}</Badge>}
                <div style={{ color: "var(--text-secondary)", fontSize: 13 }} dir="auto">{formatDateTime(inv.created_at, lang)}</div>
              </div>
              {!inv.revoked_at && (
                <Button variant="danger" onClick={() => setRevokeInviteId(String(inv.id))}>{t("inviteRevoke")}</Button>
              )}
            </div>
          ))}
        </Card>
        <ConfirmDialog
          open={revokeInviteId !== null}
          title={t("confirmSensitiveTitle")}
          message={t("confirmRevokeInviteMsg")}
          confirmLabel={t("confirm")}
          cancelLabel={t("cancel")}
          onCancel={() => setRevokeInviteId(null)}
          onConfirm={async () => {
            if (revokeInviteId) {
              setInviteError(null);
              try {
                await apiFetch(`/admin/invites/${revokeInviteId}/revoke`, { method: "POST" });
                const list = await apiFetch<{ items: Record<string, unknown>[] }>("/admin/invites");
                setInvites(list.items);
              } catch (err) {
                setInviteError(friendlyError(err));
              }
            }
            setRevokeInviteId(null);
          }}
        />
        <Card title={`${t("integrationsLabel")} (${integrations.length}) · ${t("skillsLabel")} (${skills.length})`}>
          <IntegrationsPanel integrations={integrations} onReload={onReload} />
          {skills.length === 0 && <EmptyState message={t("skillsEmpty")} hint={t("skillsEmptyHint")} />}
          {skills.map((s) => (
            <div key={String(s.id)} style={{ display: "flex", flexWrap: "wrap", justifyContent: "space-between", alignItems: "center", gap: 8, padding: 8 }}>
              <span dir="auto">{String(s.name)} v{String(s.version)} — <Badge>{SKILL_STATUS_KEYS[String(s.approval_status)] ? t(SKILL_STATUS_KEYS[String(s.approval_status)]) : statusLabel(t, s.approval_status)}</Badge></span>
              <SkillRunHistory skillId={String(s.id)} />
              {s.approval_status !== "approved" && (
                <Button variant="secondary" onClick={async () => { setActionError(null); try { await apiFetch(`/skills/${s.id}/activate`, { method: "POST" }); await onReload(); } catch (err) { setActionError(friendlyError(err)); } }}>
                  {t("activateSkill")}
                </Button>
              )}
            </div>
          ))}
          <SkillFoundryPanel soon={FEATURE_SOON.skillRun} />
          <SkillVersionsPanel skills={skills} onReload={onReload} />
        </Card>
      </div>
    );
  }

  if (mode === "account") {
    const user = (me?.user as Record<string, unknown> | undefined) || {};
    const memberships = (me?.memberships as Record<string, unknown>[] | undefined) || [];
    const activeWs = memberships.find((m) => String(m.tenant_id) === String(me?.active_tenant_id || ""));
    return (
      <Card title={t("navAccount")}>
        <p>{t("email")}: <strong dir="ltr">{String(user.email || "")}</strong></p>
        <p>{t("displayName")}: <strong dir="auto">{String(user.display_name || "")}</strong></p>
        <p>{t("workspaceName")}: <strong dir="auto">{String(activeWs?.name || me?.active_tenant_id || "")}</strong></p>
      </Card>
    );
  }

  return (
    <Card title={t("navPreferences")}>
      <div style={{ display: "flex", flexDirection: "column", gap: 14, maxWidth: 360 }}>
        <label>
          <span>{t("languageLabel")}</span>
          <select className="select" value={lang} onChange={(e) => setLang(e.target.value as "ar" | "en")}>
            <option value="ar">{t("langArabic")}</option>
            <option value="en">{t("langEnglish")}</option>
          </select>
        </label>
        <label>
          <span>{t("themeLabel")}</span>
          <select className="select" value={theme} onChange={(e) => setTheme(e.target.value as "day" | "night")}>
            <option value="night">{t("themeDark")}</option>
            <option value="day">{t("themeLight")}</option>
          </select>
        </label>
      </div>
    </Card>
  );
}
