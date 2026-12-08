"""Home Landing Page: Realistic looping steel factory video/poster background, welcome hero, 3-step guide, and shortcuts."""

from __future__ import annotations

import base64
from pathlib import Path

import streamlit as st

from src.app_layer.service import PipelineResult

from .theme import t

_HERO_POSTER_PATH = Path(__file__).resolve().parents[1] / "assets" / "steel_factory_hero.jpg"
_PRIMARY_FACTORY_MP4 = "https://assets.mixkit.co/videos/14631/14631-720.mp4"
_FALLBACK_FURNACE_WEBM = (
    "https://upload.wikimedia.org/wikipedia/commons/0/0c/"
    "%D0%92%D1%8B%D0%BF%D1%83%D1%81%D0%BA_%D1%87%D1%83%D0%B3%D1%83%D0%BD%D0%B0_"
    "%D0%B8%D0%B7_%D0%B4%D0%BE%D0%BC%D0%B5%D0%BD%D0%BD%D0%BE%D0%B9_%D0%BF%D0%B5%D1%87%D0%B8.webm"
)


@st.cache_data(show_spinner=False)
def _load_hero_poster_data_uri() -> str:
    """Read local high-resolution steel factory workers poster image as base64 data URI."""
    if _HERO_POSTER_PATH.exists():
        encoded = base64.b64encode(_HERO_POSTER_PATH.read_bytes()).decode("ascii")
        return f"data:image/jpeg;base64,{encoded}"
    return ""


def _build_factory_hero_html(poster_uri: str) -> str:
    """Build full-bleed looping steel factory video background with offline poster fallback and soft overlay."""
    poster_attr = f'poster="{poster_uri}"' if poster_uri else ""
    fallback_img = (
        f'<img class="bg-poster" src="{poster_uri}" alt="Steel factory workers and glowing furnace operations" />'
        if poster_uri
        else ""
    )

    return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8" />
<style>
  html, body {{
    margin: 0;
    padding: 0;
    width: 100%;
    height: 100%;
    overflow: hidden;
    background: #0F172A;
  }}
  .hero-bg-wrap {{
    position: relative;
    width: 100%;
    height: 100%;
    overflow: hidden;
  }}
  .bg-poster,
  .bg-video {{
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    object-fit: cover;
    object-position: center;
  }}
  .bg-poster {{
    z-index: 1;
    animation: slowZoom 28s ease-in-out infinite alternate;
  }}
  .bg-video {{
    z-index: 2;
  }}
  .bg-overlay {{
    position: absolute;
    inset: 0;
    z-index: 3;
    background: linear-gradient(
      180deg,
      rgba(248, 250, 252, 0.56) 0%,
      rgba(15, 23, 42, 0.34) 42%,
      rgba(248, 250, 252, 0.72) 100%
    );
    backdrop-filter: blur(1.5px);
  }}
  @keyframes slowZoom {{
    0% {{ transform: scale(1.0); }}
    100% {{ transform: scale(1.07); }}
  }}
</style>
</head>
<body>
  <div class="hero-bg-wrap">
    {fallback_img}
    <video class="bg-video" autoplay loop muted playsinline {poster_attr}>
      <source src="{_PRIMARY_FACTORY_MP4}" type="video/mp4" />
      <source src="{_FALLBACK_FURNACE_WEBM}" type="video/webm" />
    </video>
    <div class="bg-overlay"></div>
  </div>
</body>
</html>
"""


def _go(page_key: str) -> None:
    st.session_state["page"] = page_key
    st.rerun()


def render_home_page(result: PipelineResult) -> None:
    """Render Home landing page with looping steel factory background, welcome hero, 3-step guide, and shortcuts."""
    _ = result

    # Keep background video non-blocking (pointer-events: none) and below navbar & cards (z-index: 10)
    st.markdown(
        """
        <style>
        div[data-testid="stIFrame"],
        div[data-testid="stIFrame"] > iframe,
        iframe[title="st.iframe"] {
            position: fixed !important;
            inset: 0 !important;
            width: 100vw !important;
            height: 100vh !important;
            z-index: 0 !important;
            pointer-events: none !important;
            border: none !important;
            margin: 0 !important;
            padding: 0 !important;
        }
        [data-testid="stMain"],
        .block-container,
        .nav-shell {
            position: relative !important;
            z-index: 10 !important;
        }
        .home-hero-card {
            margin-top: 0.5rem !important;
            margin-bottom: 1.1rem !important;
            padding: 32px 34px 28px 34px !important;
            background: linear-gradient(145deg, rgba(255, 255, 255, 0.92) 0%, rgba(248, 250, 252, 0.88) 100%) !important;
            backdrop-filter: blur(16px) !important;
            -webkit-backdrop-filter: blur(16px) !important;
            box-shadow: 0 24px 60px rgba(15, 23, 42, 0.24) !important;
        }
        .home-section-pill {
            display: inline-block;
            background: rgba(255, 255, 255, 0.88);
            backdrop-filter: blur(10px);
            border: 1px solid rgba(226, 232, 240, 0.95);
            border-radius: 12px;
            padding: 6px 14px;
            margin-bottom: 10px;
            box-shadow: 0 4px 14px rgba(15, 23, 42, 0.08);
        }
        .guide-card {
            background: rgba(255, 255, 255, 0.92);
            backdrop-filter: blur(14px);
            border: 1px solid #E2E8F0;
            border-top: 4px solid #2563EB;
            border-radius: 16px;
            padding: 18px 20px;
            min-height: 162px;
            box-shadow: 0 12px 30px rgba(15, 23, 42, 0.14);
        }
        .guide-card.step2 { border-top-color: #DC2626; }
        .guide-card.step3 { border-top-color: #059669; }
        .guide-step-tag {
            font-size: 0.76rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: #2563EB;
            margin-bottom: 6px;
        }
        .guide-card.step2 .guide-step-tag { color: #DC2626; }
        .guide-card.step3 .guide-step-tag { color: #059669; }
        .guide-title {
            font-size: 1.0rem;
            font-weight: 700;
            color: #0F172A;
            margin-bottom: 8px;
        }
        .guide-text {
            font-size: 0.88rem;
            line-height: 1.52;
            color: #475569;
        }
        .shortcut-card {
            background: rgba(255, 255, 255, 0.92);
            backdrop-filter: blur(14px);
            border: 1px solid #E2E8F0;
            border-radius: 14px;
            padding: 16px 14px 12px 14px;
            min-height: 118px;
            text-align: center;
            margin-bottom: 8px;
            box-shadow: 0 10px 26px rgba(15, 23, 42, 0.12);
        }
        .shortcut-icon { font-size: 1.45rem; margin-bottom: 6px; }
        .shortcut-title { font-size: 0.94rem; font-weight: 700; color: #0F172A; margin-bottom: 4px; }
        .shortcut-desc { font-size: 0.80rem; color: #64748B; line-height: 1.38; }
        </style>
        """,
        unsafe_allow_html=True,
    )

    hero_html = _build_factory_hero_html(_load_hero_poster_data_uri())
    if hasattr(st, "iframe"):
        st.iframe(hero_html, height=760)
    else:
        st.components.v1.html(hero_html, height=760, scrolling=False)

    # 1. Centered Welcome Hero Card
    _, center_col, _ = st.columns([0.9, 2.8, 0.9])
    with center_col:
        st.markdown(
            f"""
            <div class="home-hero-card">
                <div class="home-badge">{t("home_badge")}</div>
                <h1 class="home-headline">{t("home_headline")}</h1>
                <p class="home-subtext">
                    {t("home_subtitle")}
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        btn_l, btn_a, btn_b, btn_r = st.columns([0.4, 1.5, 1.5, 0.4], gap="medium")
        with btn_a:
            if st.button(t("home_btn_dashboard"), type="primary", key="hero_launch_btn", width="stretch"):
                _go("Overview")
        with btn_b:
            if st.button(t("home_btn_schedule"), key="hero_schedule_btn", width="stretch"):
                _go("Optimisation")

    st.markdown("")

    # 2. Simple "How to Use This Website in 3 Easy Steps" Strip
    st.markdown(
        f'<div class="home-section-pill"><h3 style="margin:0; font-size:1.18rem;">{t("guide_heading").lstrip("# ")}</h3></div>',
        unsafe_allow_html=True,
    )
    s1, s2, s3 = st.columns(3, gap="medium")
    with s1:
        st.markdown(
            f"""
            <div class="guide-card">
                <div class="guide-step-tag">{t("step1_tag")}</div>
                <div class="guide-title">{t("step1_title")}</div>
                <div class="guide-text">{t("step1_text")}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with s2:
        st.markdown(
            f"""
            <div class="guide-card step2">
                <div class="guide-step-tag">{t("step2_tag")}</div>
                <div class="guide-title">{t("step2_title")}</div>
                <div class="guide-text">{t("step2_text")}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with s3:
        st.markdown(
            f"""
            <div class="guide-card step3">
                <div class="guide-step-tag">{t("step3_tag")}</div>
                <div class="guide-title">{t("step3_title")}</div>
                <div class="guide-text">{t("step3_text")}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("")

    # 3. Quick Clickable Feature Shortcuts
    st.markdown(
        f'<div class="home-section-pill"><h3 style="margin:0; font-size:1.18rem;">{t("shortcuts_heading").lstrip("# ")}</h3></div>',
        unsafe_allow_html=True,
    )
    shortcuts = [
        ("Overview", "📊", t("sc_overview_title"), t("sc_overview_desc")),
        ("Forecast", "🔮", t("sc_forecast_title"), t("sc_forecast_desc")),
        ("Anomalies", "🚨", t("sc_anomalies_title"), t("sc_anomalies_desc")),
        ("Optimisation", "⏰", t("sc_opt_title"), t("sc_opt_desc")),
        ("Reports", "📄", t("sc_reports_title"), t("sc_reports_desc")),
    ]

    sc_cols = st.columns(5, gap="medium")
    for col, (page_key, icon, title, desc) in zip(sc_cols, shortcuts):
        with col:
            st.markdown(
                f"""
                <div class="shortcut-card">
                    <div class="shortcut-icon">{icon}</div>
                    <div class="shortcut-title">{title}</div>
                    <div class="shortcut-desc">{desc}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if st.button(t("open_btn", title=title), key=f"shortcut_{page_key}", width="stretch"):
                _go(page_key)
