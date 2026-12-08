"""Bright, airy light-aesthetic theme, ambient motion background, and beginner-friendly UI helpers."""

from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st

try:
    from ..i18n.translations import LANGUAGE_OPTIONS, t
except ImportError:
    from i18n.translations import LANGUAGE_OPTIONS, t

LIGHT_PALETTE = {
    "bg": "#F8FAFC",
    "bg_blue": "#EFF6FF",
    "bg_green": "#F0FDF4",
    "card": "rgba(255, 255, 255, 0.88)",
    "plot_bg": "#F8FAFC",
    "border": "#E2E8F0",
    "text": "#0F172A",
    "body": "#334155",
    "muted": "#64748B",
    "blue": "#2563EB",
    "green": "#059669",
    "amber": "#D97706",
    "red": "#DC2626",
    "violet": "#7C3AED",
}

# Keep backward-compatible alias if imported externally
INDUSTRIAL_PALETTE = LIGHT_PALETTE


def inject_light_css() -> None:
    """Inject bright light theme, frosted white cards, and gentle floating ambient orbs."""
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;600&display=swap');

        /* Hide default Streamlit clutter while keeping sidebar toggle reachable */
        #MainMenu,
        footer,
        [data-testid="stDecoration"],
        [data-testid="stSidebarNav"] {
            display: none !important;
        }
        [data-testid="stHeader"] {
            background: rgba(248, 250, 252, 0.0) !important;
            backdrop-filter: none !important;
        }

        /* Clean high-contrast light typography */
        html, body, [class*="css"], .stApp {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            color: #0F172A;
        }
        h1, h2, h3, h4, h5, h6 {
            color: #0F172A !important;
            letter-spacing: -0.02em;
        }
        p, li, span, label {
            color: #334155;
        }
        code, pre, .mono {
            font-family: 'JetBrains Mono', monospace !important;
        }

        /* Bright airy gradient background + gentle drifting light orbs */
        [data-testid="stAppViewContainer"] {
            position: relative;
            background: linear-gradient(135deg, #F8FAFC 0%, #EFF6FF 52%, #F0FDF4 100%);
            overflow-x: hidden;
        }
        [data-testid="stAppViewContainer"]::before {
            content: "";
            position: fixed;
            inset: -20%;
            z-index: 0;
            pointer-events: none;
            background:
                radial-gradient(560px circle at 16% 18%, rgba(37, 99, 235, 0.09), transparent 62%),
                radial-gradient(520px circle at 84% 24%, rgba(5, 150, 105, 0.09), transparent 60%),
                radial-gradient(580px circle at 52% 84%, rgba(217, 119, 6, 0.05), transparent 64%);
            will-change: transform;
            animation: orbFloatA 22s ease-in-out infinite alternate;
        }
        [data-testid="stAppViewContainer"]::after {
            content: "";
            position: fixed;
            inset: 0;
            z-index: 0;
            pointer-events: none;
            background-image:
                radial-gradient(rgba(37, 99, 235, 0.08) 1px, transparent 1px),
                radial-gradient(rgba(5, 150, 105, 0.07) 1px, transparent 1px);
            background-size: 44px 44px, 64px 64px;
            background-position: 0 0, 22px 22px;
            opacity: 0.55;
            will-change: transform;
            animation: orbFloatB 30s linear infinite;
        }

        @keyframes orbFloatA {
            0% { transform: translate3d(-1.5%, -1%, 0) scale(1); }
            50% { transform: translate3d(2%, 1.5%, 0) scale(1.04); }
            100% { transform: translate3d(-1%, 2%, 0) scale(1.02); }
        }
        @keyframes orbFloatB {
            0% { transform: translate3d(0, 0, 0); }
            100% { transform: translate3d(44px, 44px, 0); }
        }

        [data-testid="stAppViewContainer"] > .main,
        [data-testid="stMain"] {
            position: relative;
            z-index: 2;
        }
        .block-container {
            padding-top: 1.25rem !important;
            padding-bottom: 2.5rem !important;
            max-width: 1380px;
        }

        /* Clean Light Sidebar */
        [data-testid="stSidebar"] {
            background: rgba(255, 255, 255, 0.94) !important;
            backdrop-filter: blur(14px);
            border-right: 1px solid #E2E8F0;
        }

        /* Frosted White Containers for Charts, Tables & Expanders */
        [data-testid="stPlotlyChart"],
        [data-testid="stDataFrame"],
        [data-testid="stExpander"] {
            background: rgba(255, 255, 255, 0.90) !important;
            backdrop-filter: blur(12px);
            border: 1px solid #E2E8F0 !important;
            border-radius: 16px !important;
            padding: 12px 14px !important;
            box-shadow: 0 10px 30px rgba(15, 23, 42, 0.06);
        }

        /* Top Navigation Shell */
        .nav-shell {
            background: rgba(255, 255, 255, 0.92);
            backdrop-filter: blur(14px);
            border: 1px solid #E2E8F0;
            border-radius: 16px;
            padding: 10px 16px;
            margin-bottom: 16px;
            box-shadow: 0 8px 26px rgba(15, 23, 42, 0.06);
        }
        .brand-pill {
            display: inline-flex;
            align-items: center;
            gap: 8px;
            font-weight: 700;
            font-size: 1.02rem;
            color: #0F172A;
        }
        .brand-dot {
            width: 9px;
            height: 9px;
            border-radius: 50%;
            background: #059669;
            box-shadow: 0 0 8px rgba(5, 150, 105, 0.5);
            display: inline-block;
        }

        /* Plain-English KPI Cards */
        .kpi-card {
            background: rgba(255, 255, 255, 0.90);
            backdrop-filter: blur(12px);
            border: 1px solid #E2E8F0;
            border-top: 4px solid #2563EB;
            border-radius: 16px;
            padding: 16px 18px;
            margin-bottom: 12px;
            box-shadow: 0 10px 30px rgba(15, 23, 42, 0.06);
            transition: transform 0.2s ease, box-shadow 0.2s ease;
        }
        .kpi-card:hover {
            transform: translateY(-2px);
            box-shadow: 0 14px 32px rgba(15, 23, 42, 0.09);
        }
        .kpi-card.green, .kpi-card.emerald { border-top-color: #059669; background: linear-gradient(180deg, rgba(240, 253, 244, 0.92) 0%, rgba(255, 255, 255, 0.94) 100%); }
        .kpi-card.blue, .kpi-card.cyan { border-top-color: #2563EB; }
        .kpi-card.amber { border-top-color: #D97706; }
        .kpi-card.red, .kpi-card.rose, .kpi-card.crimson { border-top-color: #DC2626; }

        .kpi-label {
            font-size: 0.78rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: #475569;
            margin-bottom: 6px;
        }
        .kpi-value {
            font-family: 'JetBrains Mono', monospace;
            font-size: 1.65rem;
            font-weight: 700;
            color: #0F172A;
            line-height: 1.15;
        }
        .kpi-sub {
            font-size: 0.82rem;
            color: #64748B;
            margin-top: 6px;
            line-height: 1.4;
        }

        /* "What am I looking at?" Banner */
        .explainer-banner {
            background: linear-gradient(135deg, rgba(239, 246, 255, 0.95) 0%, rgba(255, 255, 255, 0.95) 100%);
            border: 1px solid #BFDBFE;
            border-left: 5px solid #2563EB;
            border-radius: 14px;
            padding: 14px 18px;
            margin-bottom: 16px;
            box-shadow: 0 6px 20px rgba(37, 99, 235, 0.06);
        }
        .explainer-title {
            font-size: 0.88rem;
            font-weight: 700;
            color: #1E40AF;
            margin-bottom: 4px;
        }
        .explainer-body {
            font-size: 0.94rem;
            color: #1E293B;
            line-height: 1.5;
        }

        /* "Key Takeaway" Callout Below Charts */
        .takeaway-box {
            background: rgba(240, 253, 244, 0.95);
            border: 1px solid #A7F3D0;
            border-left: 4px solid #059669;
            border-radius: 12px;
            padding: 11px 16px;
            margin: 6px 0 18px 0;
            font-size: 0.92rem;
            color: #064E3B;
            line-height: 1.48;
            box-shadow: 0 4px 14px rgba(5, 150, 105, 0.06);
        }
        .takeaway-box.blue {
            background: rgba(239, 246, 255, 0.95);
            border-color: #BFDBFE;
            border-left-color: #2563EB;
            color: #1E3A8A;
        }
        .takeaway-box.amber {
            background: rgba(255, 251, 235, 0.95);
            border-color: #FDE68A;
            border-left-color: #D97706;
            color: #78350F;
        }

        /* Frosted White Section Banner */
        .section-banner {
            background: rgba(255, 255, 255, 0.90);
            backdrop-filter: blur(12px);
            border: 1px solid #E2E8F0;
            border-radius: 16px;
            padding: 16px 18px;
            margin-bottom: 14px;
            box-shadow: 0 8px 24px rgba(15, 23, 42, 0.05);
            color: #334155;
        }

        /* Before vs After Comparison Cards */
        .compare-card {
            background: rgba(255, 255, 255, 0.92);
            border: 1px solid #E2E8F0;
            border-radius: 16px;
            padding: 18px 20px;
            margin-bottom: 14px;
            box-shadow: 0 8px 24px rgba(15, 23, 42, 0.05);
        }
        .compare-card.old {
            border-top: 4px solid #DC2626;
            background: linear-gradient(180deg, rgba(254, 242, 242, 0.72) 0%, rgba(255, 255, 255, 0.95) 100%);
        }
        .compare-card.new {
            border-top: 4px solid #059669;
            background: linear-gradient(180deg, rgba(236, 253, 245, 0.78) 0%, rgba(255, 255, 255, 0.95) 100%);
        }

        /* Minimal Centered Home Hero Card */
        .home-hero-card {
            background: rgba(255, 255, 255, 0.86);
            backdrop-filter: blur(18px);
            -webkit-backdrop-filter: blur(18px);
            border: 1px solid rgba(226, 232, 240, 0.95);
            border-radius: 24px;
            padding: 44px 40px 36px 40px;
            text-align: center;
            box-shadow: 0 24px 60px rgba(15, 23, 42, 0.10), 0 4px 16px rgba(37, 99, 235, 0.06);
            margin-top: 10vh;
            margin-bottom: 18px;
        }
        .home-badge {
            display: inline-flex;
            align-items: center;
            gap: 8px;
            padding: 6px 16px;
            border-radius: 999px;
            background: #ECFDF5;
            border: 1px solid #A7F3D0;
            color: #047857;
            font-size: 0.84rem;
            font-weight: 700;
            margin-bottom: 18px;
        }
        .home-headline {
            font-size: 2.4rem;
            font-weight: 800;
            line-height: 1.15;
            color: #0F172A !important;
            margin: 0 0 14px 0;
        }
        .home-subtext {
            font-size: 1.08rem;
            line-height: 1.6;
            color: #475569;
            max-width: 640px;
            margin: 0 auto 6px auto;
        }

        /* Friendly Light Buttons */
        div.stButton > button {
            border-radius: 12px !important;
            font-weight: 600 !important;
            font-size: 0.88rem !important;
            border: 1px solid #CBD5E1 !important;
            background: #FFFFFF !important;
            color: #1E293B !important;
            box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04) !important;
            transition: all 0.18s ease !important;
        }
        div.stButton > button:hover {
            border-color: #2563EB !important;
            color: #1D4ED8 !important;
            background: #EFF6FF !important;
            transform: translateY(-1px);
        }
        div.stButton > button[kind="primary"] {
            background: linear-gradient(135deg, #059669 0%, #10B981 100%) !important;
            border: 1px solid #059669 !important;
            color: #FFFFFF !important;
            box-shadow: 0 8px 20px rgba(5, 150, 105, 0.24) !important;
        }
        div.stButton > button[kind="primary"]:hover {
            background: linear-gradient(135deg, #047857 0%, #059669 100%) !important;
            color: #FFFFFF !important;
        }
        div.stButton > button[kind="primary"] p {
            color: #FFFFFF !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


# Backward-compatible alias
inject_industrial_css = inject_light_css


def render_kpi_card(
    label: str,
    value: str,
    subtitle: str = "",
    accent: str = "blue",
) -> None:
    """Render a bright frosted KPI card with plain-English helper text."""
    accent_cls = accent if accent in {"green", "emerald", "blue", "cyan", "amber", "red", "rose", "crimson"} else "blue"
    st.markdown(
        f"""
        <div class="kpi-card {accent_cls}">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-sub">{subtitle}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_explainer_banner(title: str, body: str) -> None:
    """Render a friendly 'What am I looking at?' banner at the top of a page."""
    st.markdown(
        f"""
        <div class="explainer-banner">
            <div class="explainer-title">💡 {title}</div>
            <div class="explainer-body">{body}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_takeaway(text: str, tone: str = "green") -> None:
    """Render a plain-English 1-sentence Key Takeaway callout under a chart."""
    tone_cls = tone if tone in {"green", "blue", "amber"} else "green"
    st.markdown(
        f"""
        <div class="takeaway-box {tone_cls}">
            <b>💡 Key Takeaway:</b> {text}
        </div>
        """,
        unsafe_allow_html=True,
    )


def apply_light_plotly(fig: go.Figure, title: str = "", height: int = 400) -> go.Figure:
    """Apply bright, high-contrast light styling to Plotly figures."""
    fig.update_layout(
        template="plotly_white",
        title=dict(text=title, font=dict(size=15, color="#0F172A", family="Inter, sans-serif")),
        paper_bgcolor="rgba(255,255,255,0)",
        plot_bgcolor="#F8FAFC",
        font=dict(color="#334155", size=12, family="Inter, sans-serif"),
        height=height,
        margin=dict(l=52, r=24, t=54, b=46),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1.0,
            bgcolor="rgba(255,255,255,0.7)",
            font=dict(color="#334155", size=11),
        ),
        xaxis=dict(
            gridcolor="#E2E8F0",
            zerolinecolor="#CBD5E1",
            title_font=dict(color="#334155"),
            tickfont=dict(color="#475569"),
        ),
        yaxis=dict(
            gridcolor="#E2E8F0",
            zerolinecolor="#CBD5E1",
            title_font=dict(color="#334155"),
            tickfont=dict(color="#475569"),
        ),
        hoverlabel=dict(
            bgcolor="#FFFFFF",
            bordercolor="#CBD5E1",
            font=dict(color="#0F172A", family="Inter, sans-serif"),
        ),
    )
    return fig


# Backward-compatible alias
apply_industrial_plotly = apply_light_plotly
