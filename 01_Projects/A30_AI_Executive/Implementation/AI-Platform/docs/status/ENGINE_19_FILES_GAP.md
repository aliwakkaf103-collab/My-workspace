# Engine 19 gap — File, Document & Digital Asset Intelligence

Status date: 2026-12-05. Base commit: 39aaf91. Paths below are relative to
`01_Projects/A30_AI_Executive/Implementation/AI-Platform/` unless stated
otherwise. "Code read" means the file was fetched at 39aaf91 and read for this
page; "not verified" means it was not checked and no claim is made either way.

## Design promise

`01_Projects/A30_AI_Executive/MASTER_ARCHITECTURE.md`, section 3, row 19:

> File, Document & Digital Asset Intelligence — File discovery, parsing, OCR,
> metadata, versioning, indexing, conversion, storage, and access checks.

Engine 19 has no box in the section 2 top-level diagram; that gap is already
recorded in the review notes of `MASTER_ARCHITECTURE.md`.

## Status

**Partial.** `docs/status/ENGINES_STATUS.md` lists engine 19 as Partial, and
`01_Projects/A30_AI_Executive/MASTER_PLAN_FULL_VERSION.md`, section 9, lists
it among the 7 partial engines (07, 08, 11, 14, 18, 19, 25). Document handling
exists and is indexed and searchable; the claimed OCR capability has no code,
and conversion, versioning, and file discovery were not found in the files read
for this page.

## What exists

All items below were read in the code at 39aaf91.

### Parsing and text extraction

`apps/worker/worker/documents.py` (358 lines):

- `extract_segments(raw, mime_type)` extracts text per format: PDF through
  `pypdf` (`page.extract_text()`, one segment per page, 500-page cap); DOCX by
  reading `word/document.xml` out of the OOXML zip; XLSX through `openpyxl`
  (one segment per sheet, 100,000-row cap); TXT, Markdown, and CSV as UTF-8
  text.
- `chunk_segments(...)` splits extracted text into 800-character chunks with
  150 characters of overlap, keeping `page_number` and `section_title` per
  chunk and marking every chunk `untrusted_content: True`.
- `process_document_bytes(...)` validates, extracts, chunks, embeds the chunks
  with the configured embedding provider, stores them in `document_chunks`,
  and sets the `documents` row to `indexed` (or `failed` with an error detail
  on exception). Retries first delete the old chunks for the document.
- `validate_uploaded_bytes(...)` enforces the limits: 20 MB maximum file size
  (`MAX_FILE_BYTES`), 2,000,000 extracted characters (`MAX_TEXT_CHARS`),
  executable/script payloads rejected, PDF and OOXML magic bytes checked,
  zip-bomb caps on Office containers (64 MB per entry, 128 MB total, 5,000
  entries). Accepted MIME types are PDF, DOCX, XLSX, plain text, Markdown,
  and CSV (`ALLOWED_MIME_TYPES`).
- `sanitize_upload_filename(...)` strips path segments and control characters
  and caps the name at 255 characters; Arabic filenames are preserved.

### Upload, list, get, and delete routes

`apps/api/app/main.py` (read at 39aaf91; document routes only):

- `POST /api/v1/documents/upload` (`upload_document`, line 4764):
  `require_perm("document:write")`, base64 payload, SHA-256 checksum, a
  `storage_key` of the form `tenants/<tenant_id>/documents/<id>/<filename>`,
  tenant-scoped project check when a `project_id` is given, an audit event
  (`document.uploaded`), then `process_document_bytes(...)` from
  `worker.documents` (imported at line 213).
- `GET /api/v1/documents` (line 4300, `require_perm("document:read")`) and
  `GET /api/v1/documents/{document_id}` (line 4326): tenant-scoped reads that
  exclude soft-deleted rows.
- `DELETE /api/v1/documents/{document_id}` (line 4840,
  `require_perm("document:write")`): deletes the document's chunks and tags,
  then soft-deletes the row (`status = 'deleted'`) and records an audit event
  (`document.deleted`).
- `GET /api/v1/knowledge/search` (line 4877) is the hybrid semantic and
  keyword search across documents and memory. Only the route line was read;
  its behaviour was not verified for this page.

### Reindexing

`apps/api/app/documents_reindex.py` (105 lines):

- `POST /api/v1/documents/{document_id}/reindex` (`reindex_document`,
  `require_perm("document:write")`, registered by
  `register_document_reindex`). The original upload bytes are not stored, so a
  reindex re-embeds the chunks already saved, in the same text and order, with
  the current embedding provider. Bounded to 500 chunks; a document already
  processing returns 409; a failed run restores the previous status and keeps
  the old vectors.

### Delete integrity

`apps/api/app/document_cascade.py` (33 lines):

- `orphan_counts(conn, tenant_id, document_id)` counts `document_chunks` and
  `document_tags` rows whose document is missing or soft-deleted, so a delete
  can be checked to leave no derived rows behind.

### Metadata

- Per-chunk metadata is stored in `document_chunks.metadata`: filename, page
  number, section title, and the `untrusted_content` flag
  (`process_document_bytes` in `documents.py`).
- The `documents` row stores filename, MIME type, size, SHA-256 checksum,
  page count, status, and progress (`main.py`, upload route). This is
  document-row and chunk metadata, not a separate metadata service; no
  dedicated metadata module was found in the files read.

### Access checks

- Route-level permission checks exist: `document:read` for reads and
  `document:write` for upload, reindex, and delete. Every document query read
  is tenant-scoped (`tenant_id = ?`) and excludes soft-deleted rows. No
  per-document sharing or access-control list was found in the files read;
  whether one exists elsewhere was not verified.

## What does not exist

### OCR — no code found

- The word `ocr` does not appear in any of the three files read
  (`documents.py`, `documents_reindex.py`, `document_cascade.py`).
- No OCR module exists at the checked paths (all 404 at 39aaf91):
  `apps/api/app/services/ocr.py`, `apps/worker/worker/ocr.py`,
  `apps/api/app/ocr.py`, `apps/api/app/services/document_ocr.py`.
- This agrees with the two checked sources: the review notes of
  `MASTER_ARCHITECTURE.md` record that a tree search for `ocr` returns
  nothing, and `docs/status/ENGINES_STATUS.md` records the same ("Missing:
  OCR — no OCR code found").
- Consequence, from the code read: PDF extraction uses only
  `page.extract_text()`, so a scanned or image-only PDF yields no text
  segments. `process_document_bytes` still marks such a document `indexed`
  with 0 chunks, so an image-only PDF looks finished while nothing of it is
  searchable.

### Conversion — not found in the files read

- No format-conversion step exists in the three files read: documents are
  parsed as uploaded, never converted to another format. Whether a converter
  exists elsewhere in the repo was not verified.

### Versioning — not found in the files read

- No version history exists in the files read: the `documents` row carries
  status and progress but no version number, reindex overwrites embeddings in
  place, and delete is a soft-delete. Whether versioning exists elsewhere was
  not verified.

### File discovery — not verified

- No discovery, crawl, or watch module was found in the files read, and no
  tree-wide search for one was run for this page. File discovery is
  **not verified**, not confirmed absent.

### Storage of raw bytes — not verified

- The upload route records a `storage_key` and indexes the bytes in memory,
  but no object-store write was seen in the lines read. Whether the raw bytes
  are also persisted to object storage was not verified. The reindex docstring
  states the original upload bytes are not stored, which is consistent with
  reindex working from saved chunks only.

### Digital assets beyond documents — not found in the files read

- Image files cannot be uploaded as documents: `validate_uploaded_bytes`
  rejects binary content (PNG, JPEG, GIF, BMP signatures) that does not match
  the declared text MIME type. No image, audio, or video asset handling was
  found in the files read; whether it exists elsewhere was not verified.

## Capability map

| Design capability | Status | Evidence (at 39aaf91) |
|---|---|---|
| Parsing | Exists | `documents.py`: `extract_segments` — PDF, DOCX, XLSX, TXT, MD, CSV |
| Indexing | Exists | `documents.py`: `process_document_bytes`, `chunk_segments`; `documents_reindex.py`: `reindex_document` |
| Metadata | Exists, narrow | Chunk metadata and `documents` row fields; no separate metadata module |
| Storage | Partial, not verified | `storage_key` recorded; raw-byte persistence not verified |
| Access checks | Exists, route-level | `require_perm("document:read" / "document:write")`, tenant-scoped queries |
| File discovery | Not verified | No discovery module in the files read; no tree-wide search run |
| OCR | Does not exist | No `ocr` in the files read; candidate module paths 404; both checked sources agree |
| Conversion | Not found in the files read | No conversion step in the three files read; elsewhere not verified |
| Versioning | Not found in the files read | No version field or history in the files read; elsewhere not verified |

## Review notes (2026-12-05)

- The OCR gap is the sharpest one: it is the only design capability in the
  row that two independent checked sources (`MASTER_ARCHITECTURE.md` review
  notes and `ENGINES_STATUS.md`) both record as having no code at all, and
  the code read for this page confirms it.
- The silent 0-chunk case deserves a fix before any OCR work: an image-only
  PDF is marked `indexed` with no chunks, so nothing signals that the
  document contributed no searchable text. A status or warning for "no text
  extracted" would make the OCR gap visible instead of silent.
- "Partial" here is a low bar, as in `ENGINES_STATUS.md`: document upload,
  parsing, indexing, and delete integrity exist, but four of the nine named
  capabilities (OCR, conversion, versioning, discovery) are missing or
  unverified, and storage persistence was not verified.
- `ENGINES_STATUS.md` itself was checked against the code at base commit
  `a0ebc176`, not at 39aaf91; its engine 19 row was re-checked against the
  three code files above at 39aaf91 for this page and still holds.
- No file or key was renamed in this task, so no old-string search was needed.
  No claim in this page was changed from a checked source; where this page
  says "not verified", the code was not read.
