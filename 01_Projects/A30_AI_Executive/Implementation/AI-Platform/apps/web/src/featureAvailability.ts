/**
 * Features that stay visible in the UI but are not functional end to end yet, marked
 * "قريبًا / Soon" and disabled (Ali's ask, 2026-12-05: honest labels instead of dead
 * buttons). Evidence per flag lives in docs/release/V0_1_KNOWN_LIMITS.md; flip the
 * flag to false when the feature really works and the UI becomes active again.
 */
export const FEATURE_SOON = {
  /** TTS "استمع/Listen": the Google free TTS quota returned 429 on the last recorded
   *  attempt and the known-limits doc says not to rely on it. */
  ttsListen: true,
  /** "طباعة هذه الصفحة/Print this page": window.print() is a no-op inside the Android
   *  WebView, so the button does nothing on the phone. */
  printPage: true,
  /** Device commands (admin): the server side is tested, but the phone side never
   *  picks up queued commands (known-limits: "جهة الهاتف لم تُختبر"). */
  deviceCommands: true,
  /** Skill run (Skill Foundry gallery): skill execution is switched off in production
   *  on purpose (known-limits: "تنفيذ المهارات مطفأ في الإنتاج"). */
  skillRun: true,
} as const;
