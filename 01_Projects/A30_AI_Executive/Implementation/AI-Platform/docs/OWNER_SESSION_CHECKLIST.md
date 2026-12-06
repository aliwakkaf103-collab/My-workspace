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
One line per op: S13, S16, S17, P25, P26, P27, S30, S08 with PASS / FAIL / partial / not run, plus anything that looked wrong. B2 records it in `../../../../../03_Archive/A30_AI_Executive/docs-history/PROBE_wave5_8_2026-12-04.md` Part 3.
