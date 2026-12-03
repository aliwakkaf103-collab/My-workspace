import React, { useCallback, useEffect, useState } from "react";
import { apiFetch, friendlyError } from "../../api/client";
import { Badge, Button } from "../../components/ui";
import { statusLabel } from "../../i18n/statusLabel";
import { formatDateTime } from "../../i18n/formatTime";
import { useI18n } from "../../i18n/I18nContext";

interface MailDelivery {
  id: string;
  recipient: string;
  kind: string;
  channel: string;
  status: string;
  error: string | null;
  created_at: string;
}

/** B05: transactional email delivery log (mail_deliveries) for the owner. */
export function EmailLogPanel() {
  const { t, lang } = useI18n();
  const [items, setItems] = useState<MailDelivery[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await apiFetch<{ items: MailDelivery[] }>("/admin/email-log");
      setItems(res.items || []);
    } catch (err) {
      setError(friendlyError(err));
    } finally {
      setLoading(false);
    }
  }, [t]);

  useEffect(() => {
    void load();
  }, [load]);

  return (
    <section aria-label={t("emailLogPanel")}>
      <header style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <h3>{t("emailLogPanel")}</h3>
        <Button variant="secondary" disabled={loading} onClick={() => void load()}>
          {t("refresh")}
        </Button>
      </header>
      {error ? <p role="alert">{error}</p> : null}
      {!error && !items.length && !loading ? <p>{t("emailLogEmpty")}</p> : null}
      <div className="table-wrap">
      <table>
        <thead>
          <tr>
            <th scope="col">{t("emailLogWhen")}</th>
            <th scope="col">{t("emailLogRecipient")}</th>
            <th scope="col">{t("emailLogKind")}</th>
            <th scope="col">{t("emailLogChannel")}</th>
            <th scope="col">{t("emailLogStatus")}</th>
            <th scope="col">{t("emailLogError")}</th>
          </tr>
        </thead>
        <tbody>
          {items.map((m) => (
            <tr key={m.id}>
              <td>{formatDateTime(m.created_at, lang)}</td>
              <td><bdi dir="ltr">{m.recipient}</bdi></td>
              <td>
                <Badge>{m.kind}</Badge>
              </td>
              <td dir="ltr">{m.channel}</td>
              <td>
                <Badge>{statusLabel(t, m.status)}</Badge>
              </td>
              <td dir="auto">{m.error || ""}</td>
            </tr>
          ))}
        </tbody>
      </table>
      </div>
    </section>
  );
}
