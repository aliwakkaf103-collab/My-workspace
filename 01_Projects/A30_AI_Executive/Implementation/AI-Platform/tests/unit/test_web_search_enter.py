"""Track (bg): Enter in conversation search opens the top hit."""
from pathlib import Path

TSX = (Path(__file__).resolve().parents[2] / "apps" / "web" / "src" / "screens" / "ConversationsScreen.tsx").read_text(encoding="utf-8")


def test_enter_opens_first_hit():
    assert 'e.key === "Enter"' in TSX
    assert "(hits || [])[0]" in TSX
    assert "openConversation(first.conversation_id, first.message_id)" in TSX
    # No accidental form submit / newline.
    assert "e.preventDefault();" in TSX


def test_enter_without_hits_is_a_noop():
    # The open call stays guarded behind a real hit.
    enter_block = TSX.split('e.key === "Enter"', 1)[1].split("return;", 1)[0]
    assert "if (first)" in enter_block


def test_escape_behavior_kept():
    assert 'if (e.key !== "Escape") return;' in TSX
    assert 'if (query) setQuery("");' in TSX
    assert "else searchInputRef.current?.blur();" in TSX
