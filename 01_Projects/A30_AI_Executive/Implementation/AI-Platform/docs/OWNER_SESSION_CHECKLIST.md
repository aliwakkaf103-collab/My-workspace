# Owner session checklist (about 10 minutes, the owner's owner login)

Covers the owner-only ops no QA account can reach: S13, S16, S17, P25, P26, P27 (= B13), S30, S08.
Site: https://ai-platform-0f4e.onrender.com . Use your own owner login in your own browser. Nothing here needs a model call.
Write down PASS or FAIL per step and send the list back; a screenshot per step is a bonus.
Ground rules: only touch items marked "probe" or created in this list, and delete them after. Do not paste tokens anywhere.
Free API wakes slowly: if the first screen spins, wait up to 45 seconds.

Button labels below are the English UI names (Settings, language EN). Arabic names are in the code but not listed here.

## 1. P27 / B13: health card (1 min)
1. Sign in as owner, open the screen that holds the "Platform health" card (admin area).
2. Expect: card titled "Platform health" with the deployed commit, completed/failed tasks (24h), messages (24h), "Outbox pending", accounts, "Worker" status, "LLM key" present, "Updated" time, a Refresh button.
3. PASS if every field shows a real value (no blanks, no "Unknown" for the worker unless the API just woke). Click Refresh: "Updated" changes.

## 2. S30: worker alarm (same card)
1. Expect "Worker: Healthy" (heartbeat under about 2 minutes).
2. PASS if no red alarm shows while Healthy. The alarm ("the task worker has been silent for over 2 minutes") only appears when stale; you cannot force it safely, so record "alarm not triggered, healthy state only" (partial, honest).

## 3. P26 + S13 owner path: invites (3 min)
1. Open the "Invite codes" card. Note says: type `probe-delete-me` in the note box, max uses 1, create.
2. Expect: a code shown once ("The code is shown only once - copy it now"). S13 PASS = the list loads for you (non-owners get 403).
3. The new row shows status active. Click "Revoke" on that row.
4. Expect: status changes to "Revoked". PASS.

## 4. P25: email log retry (1 min)
1. Open the "Email delivery log" card. Expect a table (when, recipient, kind, channel, status, error) with All/status filters and date from/to.
2. Filter by status Failed. If rows exist, click "Retry failed": expect "Queued: n" and/or "Not retryable: n". If there are no failed rows, record "no failed rows, retry not testable" and stop (partial).

## 5. S17 + S16: invite tier and audit event (3 min, creates one throwaway account)
The UI has no tier picker, so use the browser console while signed in as owner (F12, Console). The snippet reads your own token but never prints it.
```js
const h={Authorization:"Bearer "+localStorage.getItem("a30_access_token"),"Content-Type":"application/json"};
const B="https://a30-ai-platform-api.onrender.com/api/v1";
const r=await fetch(B+"/admin/invites",{method:"POST",headers:h,body:JSON.stringify({max_uses:1,expires_in_hours:2,note:"probe-s17-delete-me",access_tier:"subscriber"})});
console.log(r.status, Object.keys(await r.json()));
```
Expect status 201 or 200 (the code itself is in the response data; copy it from the Network tab, not from chat).
1. In a private window open the site, choose register with invite, use that code and a throwaway email you control.
2. After sign-in, open https://a30-ai-platform-api.onrender.com/api/v1/me only through the console: `(await (await fetch(B+"/me",{headers:{Authorization:"Bearer "+localStorage.getItem("a30_access_token")}})).json()).data.access_tier` in the PRIVATE window. Expect "subscriber" (S17 PASS). An invite made without access_tier should give "chat_user".
3. Back in the owner window: `(await (await fetch(B+"/audit/events",{headers:h})).json())` and look for an event named tier.granted for that new user, with old and new tier (S16 PASS).
4. Cleanup: in the owner window revoke the invite row, and delete the throwaway account from the accounts list (admin accounts, delete).
Skip this step if you do not want a throwaway account on prod: record S16/S17 as "not run".

## 5b. S08: role change (optional, 2 min, needs the throwaway account from step 5)
1. Owner console: get ids with `(await (await fetch(B+"/admin/accounts",{headers:h})).json())`, find the throwaway user and its tenant id.
2. `fetch(B+"/tenants/<tenant_id>/members/<user_id>/role",{method:"PATCH",headers:h,body:JSON.stringify({role:"reviewer"})})` expect 200.
3. In the private window, reload: the next call with the old token should answer 401 (instant revocation, S08 PASS). Sign in again to continue. Then delete the account as in step 5.4.
If ids are hard to find, skip and record "not run".

## Send back
One line per op: S13, S16, S17, P25, P26, P27, S30, S08 with PASS / FAIL / partial / not run, plus anything that looked wrong. B2 records it in docs/PROBE_wave5_8_2026-12-04.md Part 3.

## Review notes (2026-12-05)

Clarity pass, task 74 (branch `muse/owner-session-checklist-review`). Every step name was
checked against the live UI labels; three small label fixes were made in this file, everything
else matched and was left as written. Facts, numbers and dates were not changed.

Checked live (all HTTP 200, fetched 2026-12-05 from `main`, file identical at base commit
68c3855 — verified byte-for-byte against the 68c3855 raw copy):
- `apps/web/src/i18n/translations.ts` (en + ar strings)
- `apps/web/src/admin/HealthPanel.tsx` (health card rendering)
- `apps/web/src/admin/security/EmailLogPanel.tsx` (email log panel)
- `apps/api/app/member_roles_api.py`, `tests/unit/test_invite_tier_s17.py`,
  `tests/unit/test_tier_audit_s16.py`, `tests/unit/test_member_roles_route_s08.py`
- `docs/PROBE_wave5_8_2026-12-04.md` exists live (referenced in "Send back").
- `apps/web/src/i18n/arCopy.test.ts` was read first; this file has no Arabic wording, so no
  Arabic decisions were needed (no tanwin / sfStep2 issue applies here).

Fixes made (label did not match the current English UI label):
- Step 1: "pending events" -> "Outbox pending" (`healthOutbox`, translations.ts:1113;
  rendered by HealthPanel.tsx:79). The Arabic string ("أحداث بانتظار النشر", "events pending")
  is likely where "pending events" came from, but the English UI shows "Outbox pending".
- Step 1: "last updated time" / "last updated" -> "Updated" (`healthUpdatedAt`,
  translations.ts:1115; rendered by HealthPanel.tsx:84).
- Step 3: quoted "shown only once, copy it now" -> "The code is shown only once - copy it now"
  (`inviteCodeShownOnce`, translations.ts:1133; plain hyphen, as in the UI).

Verified matching — no change needed:
- Step 1: "Platform health" (`healthTitle`), "Deployed commit" (`healthCommit`),
  "Tasks completed (24h)" / "failed" (`healthCompleted24` / `healthFailed24`),
  "Messages (24h)" (`healthMessages24`), "Accounts" (`healthAccounts`), "Worker"
  (`healthWorker`), "LLM key" (`healthLlmKey`), "Present" (`healthYes`), "Refresh"
  (`healthRefresh`), "Unknown" (`healthWorkerUnknown`) — all rendered by HealthPanel.tsx.
- Step 2: "Worker: Healthy" (`healthWorker` + `healthWorkerOk`); alarm quote "the task worker
  has been silent for over 2 minutes" is an exact substring of `healthWorkerAlarm`
  (translations.ts:1939), shown by HealthPanel.tsx:33 when the worker is stale.
- Step 3: "Invite codes" (`inviteCodesTitle`), note box "Note (who is it for)"
  (`inviteNotePlaceholder`), "Max uses" (`inviteMaxUses`), "Revoke" (`inviteRevoke`),
  "Revoked" (`inviteRevoked`), "Active" (`inviteActiveLabel`); non-owner invite create
  returns 403 (test_invite_tier_s17.py:147-148).
- Step 4: "Email delivery log" (`emailLogPanel`), columns When / Recipient / Kind / Channel /
  Status / Error (`emailLogWhen` etc.), "All" filter (`emailLogFilterAll`), "Failed" filter
  option (`statusFailed`), "From date" / "To date" (`emailLogDateFrom` / `emailLogDateTo`),
  "Retry failed" (`emailLogRetryFailed`); retry message renders "Queued: n / Not retryable: n"
  (`emailLogRetryQueued` / `emailLogRetrySkipped`, EmailLogPanel.tsx:52-53).
- Step 5: invite create returns 201 (test_invite_tier_s17.py:107,115); default tier is
  "chat_user", `access_tier: "subscriber"` sets "subscriber" (same file:105-117); tier change
  writes a `tier.granted` audit event with old/new tier (test_tier_audit_s16.py:66).
- Step 5b: PATCH `/api/v1/tenants/{tenant_id}/members/{user_id}/role` returns 200 and the old
  token then answers 401 on `/me` (test_member_roles_route_s08.py:97-105); "reviewer" is a
  valid role (`Role.REVIEWER`, member_roles_api.py:40,67).

Open items / not verified live (lead verifies; no build/test run was done here):
- Behaviour claims (403 for non-owners on the list, 201/200 on invite create, `tier.granted`
  appearing in `/audit/events`, 401 after a role change) were checked against the API unit
  tests above, not against a live run.
- "Free API wakes slowly ... wait up to 45 seconds" and the "about 10 minutes" estimate were
  left as written; no live source was checked for them.
- The invite-codes card was verified by its label (`inviteCodesTitle`); the component file
  itself was not traced.
