from pathlib import Path

SRC = (Path(__file__).resolve().parents[2] / "apps/web/src/screens/KnowledgeAndGovernanceScreens.tsx").read_text(encoding="utf-8")


def test_repeated_row_buttons_name_their_row():
    """Screen-reader users hear a list of identical 'Approve'/'Delete' buttons otherwise."""
    assert 'aria-label={`${t("approve")}: ${String(a.action_type)}`}' in SRC
    assert 'aria-label={`${t("reject")}: ${String(a.action_type)}`}' in SRC
    assert 'aria-label={`${t("delete")}: ${String(d.filename)}`}' in SRC
    # Memory delete lives in the per-item overflow menu (phone feedback), but still names its row.
    assert 'ariaLabel: `${t("delete")}: ${String(m.content).slice(0, 60)}`' in SRC
