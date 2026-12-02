import React from "react";
import { AuditExplorerPanel } from "./AuditExplorerPanel";
import { BudgetOverviewPanel } from "./BudgetOverviewPanel";
import { EmailLogPanel } from "./EmailLogPanel";
import { IncidentsBoard } from "./IncidentsBoard";
import { IntegrationHealthPanel } from "./IntegrationHealthPanel";
import { LoginHeatmapPanel } from "./LoginHeatmapPanel";
import { RateLimitPanel } from "./RateLimitPanel";

/**
 * Lane B registry: super-admin security panels mounted under the SOC screen.
 * Each B-track adds its panel component here; App.tsx mounts this once.
 */
export function AdminSecurityPanels() {
  return (
    <div className="admin-security-panels">
      <IncidentsBoard />
      <LoginHeatmapPanel />
      <IntegrationHealthPanel />
      <RateLimitPanel />
      <BudgetOverviewPanel />
      <AuditExplorerPanel />
      <EmailLogPanel />
    </div>
  );
}
