#!/usr/bin/env bash
set -euo pipefail
umask 077

BACKUP_FILE="${1:?Usage: restore_postgres.sh <backup_file.dump|backup_file.dump.age>}"
: "${ADMIN_DATABASE_URL:?ADMIN_DATABASE_URL (pointing to a maintenance database such as postgres) must be set}"
VERIFY_DB="${VERIFY_DB:-a30_restore_verify}"
if [[ ! "$VERIFY_DB" =~ ^a30_restore_[A-Za-z0-9_]{1,50}$ ]]; then
  echo "[restore] VERIFY_DB must use the isolated a30_restore_ prefix." >&2
  exit 1
fi

RESTORE_DIR="$(mktemp -d)"
trap 'rm -rf "$RESTORE_DIR"' EXIT
RESTORE_FILE="$BACKUP_FILE"

if [[ "$BACKUP_FILE" == *.age ]]; then
  : "${AGE_IDENTITY:?AGE_IDENTITY must point to the locally stored age private identity file}"
  command -v age >/dev/null || { echo "[restore] age is required to decrypt this backup" >&2; exit 1; }
  if [[ ! -f "${BACKUP_FILE}.sha256" ]]; then
    echo "[restore] Encrypted backup checksum file is missing." >&2
    exit 1
  fi
  echo "[restore] Verifying encrypted backup checksum..."
  (cd "$(dirname "$BACKUP_FILE")" && sha256sum -c "$(basename "$BACKUP_FILE").sha256")
  RESTORE_FILE="${RESTORE_DIR}/restored.dump"
  age --decrypt --identity "$AGE_IDENTITY" --output "$RESTORE_FILE" "$BACKUP_FILE"
else
  if [[ -f "${BACKUP_FILE}.sha256" ]]; then
    echo "[restore] Verifying SHA-256 checksum..."
    (cd "$(dirname "$BACKUP_FILE")" && sha256sum -c "$(basename "$BACKUP_FILE").sha256")
  fi
fi

echo "[restore] Verifying archive readability..."
pg_restore --list "$RESTORE_FILE" >/dev/null

ADMIN_BASE="${ADMIN_DATABASE_URL%%\?*}"
ADMIN_QUERY=""
if [[ "$ADMIN_DATABASE_URL" == *\?* ]]; then
  ADMIN_QUERY="?${ADMIN_DATABASE_URL#*\?}"
fi
ADMIN_DATABASE_NAME="${ADMIN_BASE##*/}"
if [[ "$ADMIN_DATABASE_NAME" == "$VERIFY_DB" ]]; then
  echo "[restore] Refusing to drop the database used by ADMIN_DATABASE_URL." >&2
  exit 1
fi
VERIFY_URL="${ADMIN_BASE%/*}/${VERIFY_DB}${ADMIN_QUERY}"

echo "[restore] Recreating isolated verification database ${VERIFY_DB}..."
psql "$ADMIN_DATABASE_URL" -v ON_ERROR_STOP=1 -c "DROP DATABASE IF EXISTS \"$VERIFY_DB\" WITH (FORCE);"
psql "$ADMIN_DATABASE_URL" -v ON_ERROR_STOP=1 -c "CREATE DATABASE \"$VERIFY_DB\";"

echo "[restore] Restoring into isolated verification database..."
pg_restore --no-password --exit-on-error --no-owner --no-privileges --dbname="$VERIFY_URL" "$RESTORE_FILE"

echo "[restore] Verifying RLS enforcement and Alembic state..."
RLS_COUNT="$(psql "$VERIFY_URL" -v ON_ERROR_STOP=1 -Atqc "
SELECT count(*)
FROM pg_class c
JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE n.nspname = 'public' AND c.relforcerowsecurity = true;
")"
if [[ ! "$RLS_COUNT" =~ ^[0-9]+$ ]] || (( RLS_COUNT < 1 )); then
  echo "[restore] No FORCE RLS tables were found in the restored database." >&2
  exit 1
fi
psql "$VERIFY_URL" -v ON_ERROR_STOP=1 -Atqc "SELECT version_num FROM alembic_version LIMIT 1;" >/dev/null

echo "[restore] PASS: encrypted/plain backup restored and RLS verified in ${VERIFY_DB}."
