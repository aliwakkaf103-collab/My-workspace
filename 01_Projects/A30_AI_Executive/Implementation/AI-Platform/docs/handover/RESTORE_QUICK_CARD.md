# Restore quick card — restore the database from a dump

One page for the owner. Full detail: `docs/DISASTER_RECOVERY.md`,
`docs/OPERATIONS_RUNBOOK.md` §5, `docs/BACKUP_STATUS.md`.

## What exists today

- Production data lives in Neon. A weekly encrypted Neon dump is scheduled
  as an Instinct backup task running `scripts/neon_backup.py`; verify a new
  encrypted dump lands on the owner's cloud drive after each run.
  Source: `docs/DISASTER_RECOVERY.md` status banner (2026-12-03).
- A restore was proven end-to-end on 2026-12-03: 50 of 50 tables, 47 with
  identical row counts, 3 differing only by rows written after the dump.
  Source: `docs/DISASTER_RECOVERY.md` status banner and review notes.
- RPO ≤ 15 minutes and RTO ≤ 30 minutes are design targets, not achieved
  service levels. No production RPO or RTO has been measured. Do not
  advertise them as met.
  Source: `docs/DISASTER_RECOVERY.md` §1.
- The old Render Postgres is suspended 2026-12-24 and deleted about
  2027-01-07. Do not remove `A30_NEON_MIGRATION_URL` or
  `MIGRATION_DATABASE_URL`.
  Source: `docs/DISASTER_RECOVERY.md` status banner.

## Restore in 5 steps

1. **Take the newest encrypted dump** from the owner's cloud drive.
   Source: `docs/OPERATIONS_RUNBOOK.md` §5 step 1.
2. **Decrypt it locally** with the backup passphrase (never paste the
   passphrase into the repo, a chat, or a ticket):
   `openssl enc -d -aes-256-cbc -pbkdf2 -iter 200000 -in X.enc -out X.dump -pass file:PASS`
   Source: `scripts/neon_backup.py` header; `docs/OPERATIONS_RUNBOOK.md`
   §5 step 2.
3. **Restore into a throwaway branch first, never straight into live.**
   Use `infra/backup/restore_postgres.sh`, which verifies the SHA-256
   checksum, restores into a verification database, re-grants the
   `ai_app_user` role, and checks tenant RLS enforcement.
   Source: `docs/OPERATIONS_RUNBOOK.md` §5 step 3;
   `infra/backup/restore_postgres.sh`;
   `docs/DISASTER_RECOVERY.md` §2.
4. **Compare table and row counts against live.** Only if they look right,
   repoint the API's database environment variables at the restored branch
   and redeploy.
   Source: `docs/OPERATIONS_RUNBOOK.md` §5 steps 3–4.
5. **Delete the throwaway branch when done**, and record the restore (times,
   counts, problems) in `01_Projects/A30_AI_Executive/AI_STATE.md`.
   Source: `docs/OPERATIONS_RUNBOOK.md` §5 step 4;
   `docs/DISASTER_RECOVERY.md` §2 (record timestamps, dump size, checksum,
   restore duration, measured RPO/RTO).

## How you know a backup is fresh

- The backup script can report to the app (`POST /api/v1/ops/backup-report`)
  when run with `--report-url` and `--report-token-file`. With monitoring on
  (`A30_MONITORS_ENABLED=true`), owners get one in-app notification per day
  when there is no report, the last report failed, or the last report is
  older than `A30_BACKUP_MAX_AGE_DAYS` (default 8, for a weekly job).
  Source: `docs/BACKUP_STATUS.md`.
- A report proves the script finished, not that a dump is restorable. Keep
  the periodic restore proof from `docs/DISASTER_RECOVERY.md`.
  Source: `docs/BACKUP_STATUS.md`, risks.

## What not to do

- Do not restore straight into the live database without the throwaway
  comparison first.
  Source: `docs/OPERATIONS_RUNBOOK.md` §5 steps 3–4.
- Do not open the database IP allowlist to `0.0.0.0/0` to run a one-off
  backup.
  Source: `docs/DISASTER_RECOVERY.md` §1.
- Do not treat the Redis/Key Value store as durable: it has persistence
  disabled, so queued events in Redis can disappear after a restart. The
  durable record is the outbox rows in Postgres.
  Source: `docs/DISASTER_RECOVERY.md` §3.
- A green CI backup test or a healthy readiness endpoint does not satisfy
  the production recovery gates in `docs/DISASTER_RECOVERY.md` §4.
  Source: `docs/DISASTER_RECOVERY.md` §4.

## Review notes (2026-12-05)

- `docs/DISASTER_RECOVERY.md` contradicts itself on Neon: the 2026-12-03
  banner says production lives in Neon and a restore was proven, while
  §1–§2 (written 2026-11-30) still say Neon holds no production rows and
  "the production database has not yet been copied". This card follows the
  banner (the newer statement); the lead still has to reconcile §1–§2.
- Whether a new dump actually lands on the owner's cloud drive after each
  weekly run is an operational check outside the repo and was not verified
  here. Source: `docs/DISASTER_RECOVERY.md` review notes (tasks 48, 192).
- The backup passphrase is a secret: this card names the setting only,
  never a value. The old passphrase must be kept to decrypt old dumps if
  it is ever rotated. Source: `docs/OPERATIONS_RUNBOOK.md` §4.
- No Arabic wording in this file; `apps/web/src/i18n/arCopy.test.ts` was
  read first per protocol (tanwin-then-alef, `sfStep2` has no "(manifest)").
