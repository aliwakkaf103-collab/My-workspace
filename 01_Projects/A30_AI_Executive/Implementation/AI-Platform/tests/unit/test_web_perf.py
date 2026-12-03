from pathlib import Path

SRC = Path(__file__).resolve().parents[2] / "apps/web/src"


def test_rare_screens_are_lazy_and_wrapped():
    a = (SRC / "App.tsx").read_text()
    for name in ("SubscriberPanels", "SocSecurityScreen", "AdminSecurityPanels"):
        assert f"const {name} = React.lazy(" in a
    assert 'import { SocSecurityScreen }' not in a and 'import { SubscriberPanels }' not in a
    assert a.count("<ChunkBoundary") == 2 and a.count("<React.Suspense") == 2
    tr = (SRC / "i18n/translations.ts").read_text()
    assert tr.count("chunkLoadFailed:") == 2


def test_chunk_boundary_offers_retry():
    s = (SRC / "components/lazy.tsx").read_text()
    assert "getDerivedStateFromError" in s and "window.location.reload" in s


def test_images_decode_async():
    assert 'decoding="async"' in (SRC / "attachments/MessageAttachments.tsx").read_text()
