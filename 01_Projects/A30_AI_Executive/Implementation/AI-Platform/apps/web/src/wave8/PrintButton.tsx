import React from "react";
import { useI18n } from "../i18n/I18nContext";
import { Button } from "../components/ui";

/** W33: opens the browser print dialog; wave8.css strips the app chrome for print. */
export function PrintButton() {
  const { t } = useI18n();
  return (
    <div className="w8-print-row w8-noprint">
      <Button variant="secondary" onClick={() => window.print()}>{t("w8Print")}</Button>
    </div>
  );
}
