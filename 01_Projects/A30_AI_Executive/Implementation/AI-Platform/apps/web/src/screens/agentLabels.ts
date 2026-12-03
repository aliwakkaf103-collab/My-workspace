const EASTERN_DIGITS = "٠١٢٣٤٥٦٧٨٩";

// Catalog agents only carry an Arabic display name. In English show the agent
// key as a readable title ("data_analyst" -> "Data Analyst") instead of Arabic
// text inside an English interface.
export function agentDisplayName(ag: { agent_key?: unknown; name_ar?: unknown }, lang: string): string {
  const key = String(ag.agent_key ?? "");
  if (lang === "en" && key) {
    return key.split(/[_\-\s]+/).filter(Boolean).map((w) => w[0].toUpperCase() + w.slice(1)).join(" ");
  }
  return String(ag.name_ar || key);
}

// Eastern Arabic digits and decimal separator for a numeric value in Arabic UI.
export function localizeNumberText(value: unknown, lang: string): string {
  const text = String(value ?? "");
  if (lang !== "ar") return text;
  return text.replace(/\d/g, (d) => EASTERN_DIGITS[Number(d)]).replace(/\./g, "٫");
}
