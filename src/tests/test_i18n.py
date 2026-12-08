"""Tests for English, Hindi, and Telugu multilingual support across the Streamlit UI."""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.i18n.translations import LANGUAGE_OPTIONS, TRANSLATIONS, t


def test_all_translation_keys_complete() -> None:
    """Every key in TRANSLATIONS must provide non-empty en, hi, and te strings."""
    assert set(LANGUAGE_OPTIONS.keys()) == {"en", "hi", "te"}
    assert len(TRANSLATIONS) > 50

    for key, lang_map in TRANSLATIONS.items():
        for code in ("en", "hi", "te"):
            assert code in lang_map, f"Missing '{code}' for key '{key}'"
            assert isinstance(lang_map[code], str) and lang_map[code].strip(), f"Empty '{code}' for key '{key}'"

    assert t("missing_nonexistent_key", lang="hi") == "missing_nonexistent_key"
    assert t("nav_home", lang="xx") == TRANSLATIONS["nav_home"]["en"]


def test_multilingual_app_navigation_and_switching() -> None:
    """Switch lang between en, hi, and te across Home and all 5 views with zero errors."""
    from streamlit.testing.v1 import AppTest

    at = AppTest.from_file(str(PROJECT_ROOT / "app" / "app.py"), default_timeout=30)
    at.run()
    assert not at.exception
    assert at.session_state["lang"] == "en"
    assert at.session_state["page"] == "Home"

    at.selectbox(key="lang_selector").set_value("hi").run()
    assert not at.exception
    assert at.session_state["lang"] == "hi"
    assert at.session_state["page"] == "Home"
    assert at.button(key="nav_Overview").label == TRANSLATIONS["nav_overview"]["hi"]

    for page_key in ("Overview", "Forecast", "Anomalies", "Optimisation", "Reports"):
        at.button(key=f"nav_{page_key}").click().run()
        assert not at.exception, f"Hindi failed on {page_key}: {at.exception}"
        assert at.session_state["page"] == page_key

    at.selectbox(key="lang_selector").set_value("te").run()
    assert not at.exception
    assert at.session_state["lang"] == "te"
    assert at.session_state["page"] == "Reports"
    assert at.button(key="nav_Home").label == TRANSLATIONS["nav_home"]["te"]

    for page_key in ("Overview", "Forecast", "Anomalies", "Optimisation", "Home"):
        at.button(key=f"nav_{page_key}").click().run()
        assert not at.exception, f"Telugu failed on {page_key}: {at.exception}"
        assert at.session_state["page"] == page_key
