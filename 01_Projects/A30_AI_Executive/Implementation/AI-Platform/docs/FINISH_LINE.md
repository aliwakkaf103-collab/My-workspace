# A30 AI Executive: finish line (no new scope)

> **Update 2026-12-03 ~23:10.** Item 1 (Android): the WebView hang is fixed (build target chrome80, deployed 4cc4b379) and Firebase Robo run 4 on a Pixel 5 shows the site rendering; the owner's own phone check is still open. Item 4 (tally): waves 1 to 4 are 41 live / 4 partial / 6-7 owner-only or unit-only / 1 unprovable of 51; Wave 5 is deployed with 7 of 13 live-probed. Item 7 (restore proven): yes, 2026-12-03. Item 11: Waves 5 to 8 are reinstated; Wave 5 deployed, Waves 6 to 8 in progress. The matrix file is `MATRIX_wave34.md` (older text here says `docs/MATRIX`).


Date written: 2026-12-03. Each item has one yes/no check. The project is done when all eleven are "yes".
"Live" means checked on the deployed build or on the owner's real phone, not only in unit tests.

1. Android v2.1.0 opens the site. Check: the owner installs app-debug.apk (from the A30-debug-apk artifact of the "A30 Android build" workflow — see docs/ANDROID_INSTALL.md), the loading screen shows "v2.1.0 (3)", then the website login appears in Arabic RTL and he signs in. Yes/no, by screenshot.
2. On the phone, three WebView behaviours work: Back button goes back one page, a file upload works (for example into Knowledge), a download or export lands in Downloads. Check: three separate yes/no taps by the owner.
3. Phone control from Settings: pair with a code from the website, run one safe command, see it complete on the website. Check: yes/no on the phone (server side already 15/15 live; device side not yet tested).
4. The capped 100-op list (waves 1 to 4, 51 ops): every op live-counted. Today 40 live, 3 partial, 8 built but not counted. Check: docs/MATRIX shows 51 of 51 PASS on the live build.
5. Arabic placeholder strings added by me are reviewed by the owner. Check: the owner marks each reviewed or changed in one list; zero left unreviewed.
6. Database safety: the weekly encrypted Neon dump to the owner's cloud drive is running. Check: the drive holds at least 2 dumps, 7 days apart, and the newest decrypts and lists with pg_restore.
7. Restore proven once: restore the newest dump into a throwaway Neon branch and count tables and rows against live. Check: counts match, then the branch is deleted.
8. Neon free cap safe: compute use stays under 100 CU-h for December and the endpoint suspends when idle. Check: Neon project compute_time_seconds under 360000 on 2026-12-31, and endpoint state shows idle at least once.
9. One free CI route for tests and APK builds is chosen by the owner and runs green once (GitHub Actions is failing today; Render deploys do not depend on it). Check: one green run of the chosen route on current main.
10. Voice: one single text-to-speech call succeeds live (not a burst) once the Google quota recovers. Check: HTTP 200 with audio on the live API.
11. Waves 5 to 8 (48 ops, reinstated by the owner on 2026-12-03): every op built, gated and live-probed. Check: docs/MATRIX shows 48 of 48 PASS on the live build. Nothing is shown to the owner until tested and ready. Status today (2026-12-04): waves 5 to 8 are built and gated on main; the collective live-probe pass is still pending, so no reinstated op is counted live yet.

## Review notes (2026-12-05)

- Item 1 APK name corrected: FINISH_LINE.md said the owner installs `A30-debug-2.1.0.apk`, but no such file exists. Verified live 2026-12-05 against `.github/workflows/a30-android-apk.yml` (artifact `A30-debug-apk`, path `.../apk/debug/app-debug.apk`) and `docs/ANDROID_INSTALL.md` (artifact `A30-debug-apk`, a zip holding `app-debug.apk`; install `app-debug.apk`). The version string `v2.1.0 (3)` in item 1 is correct — ANDROID_INSTALL.md gives the app as `com.a30.executive`, v2.1.0 (3) — so it is unchanged.
- No Arabic wording changed in this file (item 1 has no Arabic text); `apps/web/src/i18n/arCopy.test.ts` was read first per the task rules (tanwin-then-alef ًا; sfStep2 has no "(manifest)").
- No other item touched: scope is item 1 wording only.
