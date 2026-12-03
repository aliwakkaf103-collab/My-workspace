"""Track (az): unread-count badge uses Eastern Arabic digits in Arabic."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TSX = (ROOT / "apps/web/src/screens/ConversationsScreen.tsx").read_text()
CORE = (ROOT / "apps/web/src/screens/CoreScreens.tsx").read_text()


def test_unread_badge_localizes_digits():
    assert "export function localizeDigits" in CORE
    assert 'import { localizeDigits, relativeTime } from "./CoreScreens";' in TSX
    m = re.search(r'className="conv-unread"[^>]*>([^<]+)</span>', TSX)
    assert m, "conv-unread badge not found"
    body = m.group(1)
    assert "localizeDigits(Number(c.unread_count), lang)" in body
    assert "localizeDigits(9, lang)" in body
