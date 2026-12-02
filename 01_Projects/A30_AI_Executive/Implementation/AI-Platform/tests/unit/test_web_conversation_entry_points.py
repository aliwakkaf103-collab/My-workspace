"""Regression: new-chat-first applies only to the conversations tab; choosing a specific conversation opens that one."""
from __future__ import annotations

import re
import unittest
from pathlib import Path

WEB = Path(__file__).resolve().parents[2] / "apps" / "web" / "src"
APP = (WEB / "App.tsx").read_text(encoding="utf-8")
CHROME = (WEB / "components" / "chrome.tsx").read_text(encoding="utf-8")
SCREEN = (WEB / "screens" / "ConversationsScreen.tsx").read_text(encoding="utf-8")


def _body(src: str, header: str) -> str:
    start = src.index(header)
    return src[start : src.index("\n  };", start)]


class TestConversationEntryPoints(unittest.TestCase):
    def test_only_the_conversations_entry_bumps_the_new_chat_key(self) -> None:
        select = _body(APP, "const selectScreen")
        self.assertIn('if (id === "conversations") setChatResetKey', select)
        self.assertEqual(APP.count("setChatResetKey("), 1)

    def test_opening_a_specific_chat_never_resets_to_a_fresh_chat(self) -> None:
        open_chat = _body(APP, "const openChat")
        self.assertNotIn("setChatResetKey", open_chat)
        self.assertNotIn("selectScreen", open_chat)
        self.assertIn("setOpenRequest", open_chat)
        self.assertIn('setScreen("conversations")', open_chat)

    def test_stale_open_request_is_cleared_when_a_screen_is_selected(self) -> None:
        self.assertIn("setOpenRequest(null)", _body(APP, "const selectScreen"))

    def test_sidebar_recent_chats_call_open_chat_with_the_chat_id(self) -> None:
        self.assertIn("recentChats={recentChats} onOpenChat={openChat}", APP)
        self.assertIn("onClick={() => onOpenChat(chat.id)}", CHROME)

    def test_screen_opens_requested_conversation_and_rows_open_their_own_id(self) -> None:
        self.assertRegex(SCREEN, r"if \(openRequest\) void openConversation\(openRequest\.id\)")
        self.assertRegex(SCREEN, r"openConversation\(id\)")

    def test_history_item_opens_the_list_not_a_new_chat(self) -> None:
        self.assertIn('startView={screen === "history" ? "list" : "chat"}', APP)
        self.assertIsNone(re.search(r'id === "history"[^\n]*setChatResetKey', APP))


if __name__ == "__main__":
    unittest.main()
