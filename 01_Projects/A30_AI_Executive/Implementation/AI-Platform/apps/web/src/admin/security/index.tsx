import React from "react";
import { EmailLogPanel } from "./EmailLogPanel";

/**
 * Lane B registry: super-admin security panels mounted under the SOC screen.
 * Each B-track adds its panel component here; App.tsx mounts this once.
 */
export function AdminSecurityPanels() {
  return (
    <div className="admin-security-panels">
      <EmailLogPanel />
    </div>
  );
}
