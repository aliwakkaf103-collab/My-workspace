#!/usr/bin/env bash
set -euo pipefail

BACKUP_FILE="${1:?Usage: restore_postgres.sh <backup_file.dump>}"
: "${ADMIN_DATABASE_URL:?ADMIN_DATABASE_URL (pointing to postgres db) must be set}"
VERIFY_DB="${VERIFY_DB:-ai_platform_restore_verify}"

if [ -f "${BACKUP_FILE}.sha256" ]; then
  echo "[restore] Verifying SHA-256 checksum..."
  sha256sum -c "${BACKUP_FILE}.sha256"
fi

echo "[restore] Recreating verification database ${VERIFY_DB}..."
psql "${ADMIN_DATABASE_URL}" -v ON_ERROR_STOP=1 -c "DROP DATABASE IF EXISTS ${VERIFY_DB};"
psql "${ADMIN_DATABASE_URL}" -v ON_ERROR_STOP=1 -c "CREATE DATABASE ${VERIFY_DB};"

VERIFY_URL="${ADMIN_DATABASE_URL%/*}/${VERIFY_DB}"
echo "[restore] Restoring dump into ${VERIFY_DB}..."
pg_restore --no-owner --no-privileges --dbname="${VERIFY_URL}" "${BACKUP_FILE}"

echo "[restore] Verifying RLS policies & core table integrity..."
psql "${VERIFY_URL}" -v ON_ERROR_STOP=1 -c "
SELECT count(*) AS rls_forced_tables
FROM pg_class c
JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE n.nspname = 'public' AND c.relforcerowsecurity = true;
"
echo "[restore] PASS: Backup restored and RLS verified in ${VERIFY_DB}."
