"""Failed-send bubble shows its attachments.

Found 2026-12-03: a message with attachments that fails to send parks a retryable
failed bubble, but the bubble rendered only the caption text - the attachments
were invisible even though retry resends them. The bubble now renders the same
MessageAttachments block a sent message uses (the files are already uploaded at
pick time, so previews and downloads work in the failed state too).
"""
from pathlib import Path

SRC = Path(__file__).resolve().parents[2] / "apps/web/src"


def test_failed_bubble_renders_message_attachments() -> None:
    tsx = (SRC / "screens/ConversationsScreen.tsx").read_text(encoding="utf-8")
    failed = tsx[tsx.index("{failedSend && ("):]
    failed = failed[:failed.index("</div>")]
    assert "<MessageAttachments attachments={failedSend.attachments} />" in failed
    # The attachment list is still what the retry resends.
    assert "postMessage(failedSend.text, failedSend.attachments" in tsx
