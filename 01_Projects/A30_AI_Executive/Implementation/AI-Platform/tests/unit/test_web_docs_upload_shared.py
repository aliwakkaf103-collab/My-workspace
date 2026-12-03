from pathlib import Path

SRC = (Path(__file__).resolve().parents[2] / "apps/web/src/screens/KnowledgeAndGovernanceScreens.tsx").read_text(encoding="utf-8")


def test_documents_screen_uses_shared_upload_checks():
    body = SRC.split("async function uploadFile(file: File)", 1)[1].split("async function handleFileUpload", 1)[0]
    assert "resolveDocMime(file)" in body and "precheckFile(file, \"document\")" in body
    assert "uploadDocumentAttachment(projectId, file)" in body
    assert "String.fromCharCode(bytes[i])" not in body  # no per-byte base64 loop
    assert body.index("precheckFile") < body.index("uploadDocumentAttachment(projectId")


def test_file_input_restricts_types():
    assert 'aria-label={t("uploadDocTitle")} accept={ATTACH_ACCEPT}' in SRC
