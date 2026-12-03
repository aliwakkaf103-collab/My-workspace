import React from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { I18nProvider } from "../i18n/I18nContext";
import { TRANSLATIONS } from "../i18n/translations";
import { DeviceCommandList, COMMAND_STATUS_KEYS } from "./DeviceCommandsPanel";

const commands = [
  { id: "c1", kind: "messages.send", status: "pending_approval", created_at: new Date().toISOString() },
  { id: "c2", kind: "device.ping", status: "queued", created_at: new Date().toISOString() },
  { id: "c3", kind: "device.sync", status: "done", result: { ok: true }, created_at: new Date().toISOString() },
];

function render(rows: Record<string, unknown>[] = commands) {
  return renderToStaticMarkup(
    <I18nProvider>
      <DeviceCommandList commands={rows} lang="ar" onDecide={() => {}} />
    </I18nProvider>,
  );
}

describe("DeviceCommandList", () => {
  it("every known status has an Arabic and English label", () => {
    for (const key of Object.values(COMMAND_STATUS_KEYS)) {
      expect(TRANSLATIONS.ar[key]).toBeTruthy();
      expect(TRANSLATIONS.en[key]).toBeTruthy();
    }
  });
  it("shows approve/reject buttons named by command kind only for pending_approval rows", () => {
    const html = render();
    expect(html.match(/aria-label="[^"]*: messages\.send"/g)?.length).toBe(2);
    expect(html).not.toContain("aria-label=\"موافقة: device.ping\"");
    expect(html).not.toContain("aria-label=\"موافقة: device.sync\"");
  });
  it("renders localized status labels and the empty state", () => {
    const html = render();
    expect(html).toContain(TRANSLATIONS.ar.cmdStatusPendingApproval);
    expect(html).toContain(TRANSLATIONS.ar.cmdStatusQueued);
    expect(html).toContain(TRANSLATIONS.ar.cmdStatusDone);
    expect(render([])).toContain(TRANSLATIONS.ar.deviceCommandEmpty);
  });
});
