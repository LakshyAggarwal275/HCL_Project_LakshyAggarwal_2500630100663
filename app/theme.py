"""Centralized theme helpers, SVG line icons, and Plotly styling for Loan Intelligence."""

from __future__ import annotations

import base64
from pathlib import Path
from typing import Any

import plotly.graph_objects as go

from src.config import ICONS_DIR, PALETTE, RISK_COLORS, STATUS_COLORS

# Clean inline SVG stroke icons (no excessive emojis)
SVG_ICONS: dict[str, str] = {
    "overview": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/></svg>',
    "portfolio": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"/></svg>',
    "default": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>',
    "borrower": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>',
    "income": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="12" y1="1" x2="12" y2="23"/><path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/></svg>',
    "purpose": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/></svg>',
    "risk": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>',
    "quality": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/></svg>',
    "sql": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M21 12c0 1.66-4 3-9 3s-9-1.34-9-3"/><path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"/></svg>',
    "explorer": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>',
    "reports": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/></svg>',
    "info": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><line x1="12" y1="16" x2="12" y2="12"/><line x1="12" y1="8" x2="12.01" y2="8"/></svg>',
}


def get_logo_data_uri() -> str:
    """Load local SVG logo file as base64 data URI for reliable Streamlit embedding."""
    logo_path: Path = ICONS_DIR / "loan_intelligence_logo.svg"
    if logo_path.exists():
        encoded = base64.b64encode(logo_path.read_bytes()).decode("ascii")
        return f"data:image/svg+xml;base64,{encoded}"
    return ""


def apply_plotly_theme(fig: go.Figure, height: int = 370, show_legend: bool = True) -> go.Figure:
    """Apply consistent fintech design tokens, transparent background, and clean typography to Plotly figures."""
    fig.update_layout(
        template="plotly_white",
        height=height,
        font=dict(
            family="Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif",
            size=12,
            color=PALETTE["primary_text"],
        ),
        title_font=dict(size=15, color=PALETTE["primary_navy"]),
        paper_bgcolor="rgba(255,255,255,0)",
        plot_bgcolor="rgba(255,255,255,0)",
        margin=dict(l=24, r=20, t=44, b=32),
        showlegend=show_legend,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1.0,
            bgcolor="rgba(255,255,255,0.8)",
            font=dict(size=11, color=PALETTE["secondary_text"]),
        ),
        hoverlabel=dict(
            bgcolor=PALETTE["primary_navy"],
            bordercolor=PALETTE["primary_blue"],
            font_size=12,
            font_color="#FFFFFF",
        ),
    )
    fig.update_xaxes(
        showgrid=False,
        linecolor=PALETTE["border"],
        tickfont=dict(size=11, color=PALETTE["secondary_text"]),
        title_font=dict(size=12, color=PALETTE["primary_text"]),
        automargin=True,
    )
    fig.update_yaxes(
        showgrid=True,
        gridcolor="#E2E8F0",
        gridwidth=0.6,
        zeroline=False,
        linecolor=PALETTE["border"],
        tickfont=dict(size=11, color=PALETTE["secondary_text"]),
        title_font=dict(size=12, color=PALETTE["primary_text"]),
        automargin=True,
    )
    return fig


def risk_badge_style(risk_category: str) -> tuple[str, str]:
    """Return background and text hex colors for a risk category badge."""
    mapping: dict[str, tuple[str, str]] = {
        "Low Risk": ("#DCFCE7", "#15803D"),
        "Moderate Risk": ("#DBEAFE", "#1D4ED8"),
        "High Risk": ("#FEF3C7", "#B45309"),
        "Critical Risk": ("#FEE2E2", "#B91C1C"),
    }
    return mapping.get(risk_category, ("#F1F5F9", "#334155"))


def status_badge_style(loan_status: str) -> tuple[str, str]:
    """Return background and text hex colors for a loan status badge."""
    mapping: dict[str, tuple[str, str]] = {
        "Fully Paid": ("#DCFCE7", "#15803D"),
        "Current": ("#DBEAFE", "#1D4ED8"),
        "In Grace Period": ("#CCFBF1", "#0F766E"),
        "Late (31-120 days)": ("#FEF3C7", "#B45309"),
        "Charged Off": ("#FEE2E2", "#B91C1C"),
        "Default": ("#FEE2E2", "#991B1B"),
    }
    return mapping.get(loan_status, ("#F1F5F9", "#334155"))
