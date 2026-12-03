"""Track (aa): unread-run divider in the message list."""
from pathlib import Path

WEB = Path(__file__).resolve().parents[2] / "apps" / "web" / "src"


def test_divider_wiring_present():
    tsx = (WEB / "screens" / "ConversationsScreen.tsx").read_text(encoding="utf-8")
    assert "unreadDividerId" in tsx
    assert "conv-unread-divider" in tsx
    # Only when the unread run starts inside the loaded window.
    assert "unread < loaded.length" in tsx


def test_divider_uses_unread_count_from_list():
    tsx = (WEB / "screens" / "ConversationsScreen.tsx").read_text(encoding="utf-8")
    assert "loaded[loaded.length - unread].id" in tsx


def test_divider_css_present():
    css = (WEB / "styles" / "global.css").read_text(encoding="utf-8")
    assert ".conv-unread-divider" in css


def test_i18n_key_present():
    t = (WEB / "i18n" / "translations.ts").read_text(encoding="utf-8")
    assert t.count("unreadMessages:") == 2, "unreadMessages must exist in both ar and en blocks"
