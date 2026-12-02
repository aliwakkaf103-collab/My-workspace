import React from "react";
import { SubscriberBudgetCard } from "./SubscriberBudgetCard";
import { SubscriberDocumentsList } from "./SubscriberDocumentsList";
import { SubscriberIntegrationsPage } from "./SubscriberIntegrationsPage";
import { SubscriberNotificationsCenter } from "./SubscriberNotificationsCenter";
import { SubscriberDataExport } from "./SubscriberDataExport";
import { SubscriberProfileSettings } from "./SubscriberProfileSettings";
import { SubscriberAgentsList } from "./SubscriberAgentsList";
import { SubscriberUsageChart } from "./SubscriberUsageChart";
import { SubscriberMemoryBrowser } from "./SubscriberMemoryBrowser";
import { SubscriberTasksPanel } from "./SubscriberTasksPanel";

/**
 * Lane C registry: subscriber-facing self-service panels mounted under the
 * "My Space" screen. Each C-track adds its panel component here; App.tsx
 * mounts this once.
 */
export function SubscriberPanels() {
  return (
    <div className="subscriber-panels">
      <SubscriberTasksPanel />
      <SubscriberBudgetCard />
      <SubscriberMemoryBrowser />
      <SubscriberDocumentsList />
      <SubscriberIntegrationsPage />
      <SubscriberNotificationsCenter />
      <SubscriberUsageChart />
      <SubscriberAgentsList />
      <SubscriberProfileSettings />
      <SubscriberDataExport />
    </div>
  );
}
