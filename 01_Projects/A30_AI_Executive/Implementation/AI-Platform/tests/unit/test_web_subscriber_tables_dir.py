from pathlib import Path

SRC = Path(__file__).resolve().parents[2] / "apps/web/src/subscriber"


def test_mixed_language_cells_isolated_and_machine_values_ltr():
    """Filenames, memory subjects and the profile name inherit the page
    direction; ids and ISO timestamps must stay LTR."""
    docs = (SRC / "SubscriberDocumentsList.tsx").read_text()
    assert '<td dir="auto">{String(doc.filename' in docs
    assert '<td dir="ltr">{String(doc.created_at' in docs
    agents = (SRC / "SubscriberAgentsList.tsx").read_text()
    assert '<td dir="ltr" style={{ fontFamily: "monospace"' in agents
    assert '<td dir="ltr">{item.last_heartbeat_at' in agents
    mem = (SRC / "SubscriberMemoryBrowser.tsx").read_text()
    assert '<td dir="auto">{String(item.subject' in mem
    prof = (SRC / "SubscriberProfileSettings.tsx").read_text()
    assert '<strong dir="auto">{user.display_name' in prof
