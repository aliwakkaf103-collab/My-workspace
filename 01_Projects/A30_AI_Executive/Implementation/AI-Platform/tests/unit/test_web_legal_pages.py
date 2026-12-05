"""The public privacy policy and terms pages required by Google OAuth publishing."""

from pathlib import Path

WEB = Path(__file__).resolve().parents[2] / "apps" / "web"


def _read(name: str) -> str:
    path = WEB / "public" / name
    assert path.exists(), name
    return path.read_text(encoding="utf-8")


def test_privacy_page_covers_google_data_use():
    html = _read("privacy.html")
    assert 'dir="rtl"' in html and 'lang="ar"' in html
    assert "gmail.send" in html
    assert "Gemini" in html
    assert "المساعدة والدعم" in html
    assert "gmail.com" not in html and "Wakkaf" not in html
    # Limited-use disclosure required by Google API Services User Data Policy.
    assert "api-services-user-data-policy" in html


def test_terms_page_has_core_clauses():
    html = _read("terms.html")
    assert 'dir="rtl"' in html and 'lang="ar"' in html
    assert "المساعدة والدعم" in html
    assert "gmail.com" not in html and "Wakkaf" not in html
    assert "شروط الاستخدام" in html
