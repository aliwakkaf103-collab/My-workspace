"""Security: composer drafts are scoped per account and purged on logout."""
from pathlib import Path

WEB = Path(__file__).resolve().parents[2] / "apps" / "web" / "src"


def test_no_unscoped_draft_keys_left_in_screens():
    tsx = (WEB / "screens" / "ConversationsScreen.tsx").read_text(encoding="utf-8")
    assert "a30_conv_draft" not in tsx
    assert "localStorage" not in tsx


def test_app_scopes_purges_and_remounts_per_account():
    app = (WEB / "App.tsx").read_text(encoding="utf-8")
    assert "setDraftScope(String(meUser.id" in app
    assert "purgeDrafts(true)" in app
    assert "purgeDrafts();" in app
    assert "key={`conv-" in app


def test_drafts_module_scopes_keys():
    src = (WEB / "drafts.ts").read_text(encoding="utf-8")
    assert "${PREFIX}u_" in src
    assert "if (!k) return" in src
