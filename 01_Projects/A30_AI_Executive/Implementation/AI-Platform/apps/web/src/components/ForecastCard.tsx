import React, { useEffect, useState } from "react";
import { apiFetch } from "../api/client";
import { useI18n } from "../i18n/I18nContext";
import { StateBanner } from "./ui";

export type Forecast = {
  month: string;
  month_to_date_usd: number;
  avg_daily_usd: number;
  projected_month_end_usd: number;
  monthly_limit_usd: number;
  projected_pct_of_limit: number | null;
  would_exceed_limit: boolean;
  limit_reached_on: string | null;
  basis: { window_days: number; days_with_spend: number; remaining_days_in_month: number; confidence: "low" | "medium" };
};

const usd = (n: number) => `$${n.toFixed(2)}`;

/** Pure view, so tests can render it without the network. */
export function ForecastView({ f }: { f: Forecast }) {
  const { t } = useI18n();
  return (
    <section className="forecast-card" aria-label={t("forecastTitle")} style={{ marginBottom: 14 }}>
      <h3 style={{ margin: "0 0 6px" }}>{t("forecastTitle")}</h3>
      <p style={{ margin: "0 0 4px" }}>
        {t("forecastProjected")}: <strong><bdi dir="ltr">{usd(f.projected_month_end_usd)}</bdi></strong>{" "}
        {t("forecastOfLimit")} <bdi dir="ltr">{usd(f.monthly_limit_usd)}</bdi>
        {f.projected_pct_of_limit !== null && <> (<bdi dir="ltr">{f.projected_pct_of_limit}%</bdi>)</>}
      </p>
      {f.would_exceed_limit && (
        <StateBanner tone="error" message={`${t("forecastExceeds")}${f.limit_reached_on ? ` ${t("forecastAround")} ${f.limit_reached_on}` : ""}`} />
      )}
      <p className="muted-text" style={{ margin: "4px 0 0" }}>
        {t("forecastBasis")}: {f.basis.window_days} {t("forecastDays")}, {f.basis.days_with_spend} {t("forecastDaysWithSpend")},{" "}
        {f.basis.confidence === "low" ? t("forecastConfLow") : t("forecastConfMedium")}. {t("forecastAdvisory")}
      </p>
    </section>
  );
}

export function ForecastCard({ reloadKey = 0 }: { reloadKey?: number }) {
  const [f, setF] = useState<Forecast | null>(null);
  useEffect(() => {
    let live = true;
    apiFetch<Forecast>("/usage/forecast")
      .then((d) => { if (live && d && typeof d.projected_month_end_usd === "number" && d.basis) setF(d); })
      .catch(() => { if (live) setF(null); });
    return () => { live = false; };
  }, [reloadKey]);
  return f ? <ForecastView f={f} /> : null;
}
