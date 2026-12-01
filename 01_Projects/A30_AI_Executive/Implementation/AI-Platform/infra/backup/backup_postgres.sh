#!/usr/bin/env bash
set -euo pipefail
umask 077

BACKUP_DIR="${BACKUP_DIR:-/backups/postgres}"
RETENTION_DAYS="${RETENTION_DAYS:-14}"
TIMESTAMP="$(date -u +%Y%m%dT%H%M%SZ)"
TARGET_DB="${POSTGRES_DB:-a30_ai_platform_migrated}"
SAFE_TARGET_DB="$(printf '%s' "$TARGET_DB" | tr -c 'A-Za-z0-9._-' '_')"
BACKUP_FILE="${BACKUP_DIR}/${SAFE_TARGET_DB}_${TIMESTAMP}.dump"

: "${DATABASE_URL:?DATABASE_URL must be set}"
mkdir -p "$BACKUP_DIR"

echo "[backup] Starting pg_dump for ${SAFE_TARGET_DB}..."
pg_dump --format=custom --no-owner --no-privileges --no-password --dbname="$DATABASE_URL" --file="$BACKUP_FILE"
(
  cd "$BACKUP_DIR"
  sha256sum "$(basename "$BACKUP_FILE")" > "$(basename "$BACKUP_FILE").sha256"
)

echo "[backup] Verifying archive readability..."
pg_restore --list "$BACKUP_FILE" >/dev/null

echo "[backup] Pruning local backups older than ${RETENTION_DAYS} days..."
find "$BACKUP_DIR" -type f -name "*.dump*" -mtime "+${RETENTION_DAYS}" -delete

if [[ "${R2_UPLOAD_ENABLED:-false}" == "true" ]]; then
  : "${R2_ACCOUNT_ID:?R2_ACCOUNT_ID must be set}"
  : "${R2_BUCKET:?R2_BUCKET must be set}"
  : "${R2_ACCESS_KEY_ID:?R2_ACCESS_KEY_ID must be set}"
  : "${R2_SECRET_ACCESS_KEY:?R2_SECRET_ACCESS_KEY must be set}"
  : "${AGE_RECIPIENT:?AGE_RECIPIENT public key must be set}"
  command -v age >/dev/null || { echo "[backup] age is required for encrypted R2 uploads" >&2; exit 1; }
  command -v aws >/dev/null || { echo "[backup] AWS CLI is required for R2 uploads" >&2; exit 1; }
  [[ "$R2_ACCOUNT_ID" =~ ^[A-Fa-f0-9]{32}$ ]] || { echo "[backup] R2_ACCOUNT_ID must be a 32-character Cloudflare account ID" >&2; exit 1; }

  ENCRYPTED_FILE="${BACKUP_FILE}.age"
  age --encrypt --recipient "$AGE_RECIPIENT" --output "$ENCRYPTED_FILE" "$BACKUP_FILE"
  test -s "$ENCRYPTED_FILE"
  ENCRYPTED_SHA256="$(sha256sum "$ENCRYPTED_FILE" | awk '{print $1}')"
  printf '%s  %s\n' "$ENCRYPTED_SHA256" "$(basename "$ENCRYPTED_FILE")" > "${ENCRYPTED_FILE}.sha256"

  export AWS_ACCESS_KEY_ID="$R2_ACCESS_KEY_ID"
  export AWS_SECRET_ACCESS_KEY="$R2_SECRET_ACCESS_KEY"
  export AWS_DEFAULT_REGION=auto
  export AWS_EC2_METADATA_DISABLED=true
  R2_ENDPOINT="${R2_ENDPOINT:-https://${R2_ACCOUNT_ID}.r2.cloudflarestorage.com}"
  R2_PREFIX="${R2_PREFIX:-a30-ai-executive/postgres}"
  R2_PREFIX="${R2_PREFIX#/}"
  R2_PREFIX="${R2_PREFIX%/}"
  OBJECT_NAME="$(basename "$ENCRYPTED_FILE")"
  if [[ -n "$R2_PREFIX" ]]; then
    OBJECT_KEY="${R2_PREFIX}/${OBJECT_NAME}"
  else
    OBJECT_KEY="$OBJECT_NAME"
  fi

  echo "[backup] Uploading client-side encrypted backup to private R2 bucket..."
  aws s3 cp "$ENCRYPTED_FILE" "s3://${R2_BUCKET}/${OBJECT_KEY}" \
    --endpoint-url "$R2_ENDPOINT" \
    --metadata "sha256=${ENCRYPTED_SHA256}" \
    --only-show-errors
  aws s3 cp "${ENCRYPTED_FILE}.sha256" "s3://${R2_BUCKET}/${OBJECT_KEY}.sha256" \
    --endpoint-url "$R2_ENDPOINT" --only-show-errors

  REMOTE_SIZE="$(aws s3api head-object --bucket "$R2_BUCKET" --key "$OBJECT_KEY" \
    --endpoint-url "$R2_ENDPOINT" --query ContentLength --output text)"
  REMOTE_SHA256="$(aws s3api head-object --bucket "$R2_BUCKET" --key "$OBJECT_KEY" \
    --endpoint-url "$R2_ENDPOINT" --query 'Metadata.sha256' --output text)"
  LOCAL_SIZE="$(wc -c < "$ENCRYPTED_FILE" | tr -d ' ')"
  [[ "$REMOTE_SIZE" == "$LOCAL_SIZE" ]] || { echo "[backup] R2 object size verification failed" >&2; exit 1; }
  [[ "$REMOTE_SHA256" == "$ENCRYPTED_SHA256" ]] || { echo "[backup] R2 object checksum metadata verification failed" >&2; exit 1; }

  echo "[backup] R2 upload verified: ${OBJECT_KEY}"
  if [[ "${DELETE_LOCAL_BACKUP:-false}" == "true" ]]; then
    rm -f "$BACKUP_FILE" "${BACKUP_FILE}.sha256" "$ENCRYPTED_FILE" "${ENCRYPTED_FILE}.sha256"
    echo "[backup] Removed local plaintext and ciphertext copies after verified upload."
  fi
fi

echo "[backup] Completed local backup: ${BACKUP_FILE}"
