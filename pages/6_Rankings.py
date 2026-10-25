"""Rankings - ICC player and team rankings from the Cricbuzz API (men and women)."""

from __future__ import annotations

import plotly.express as px  # charts
import streamlit as st  # UI

from api.cricbuzz_client import CricbuzzClient  # API access
from config import get_settings  # key status
from services import ranking_service as ranks  # snapshots
from utils.exceptions import CricbuzzError  # our errors
from utils.theme import (
    caution,
    note,
    page_title,
    render_table,
    show_chart,
)  # UI helpers
from utils.ui_helpers import end_page, setup_page, show_error  # shared helpers

setup_page("Rankings")
page_title(
    "ICC Rankings",
    "Official ICC rankings for players and teams - men's and women's",
    "award",
)


@st.cache_data(ttl=3600, show_spinner=False)
def load_ranking(category: str, fmt: str, women: bool):
    """Fetch from the API and store a snapshot (cached for an hour)."""
    return ranks.fetch_and_store(CricbuzzClient(), category, fmt, women)


c1, c2, c3 = st.columns(3)
competition = c1.radio("Competition", ["Men", "Women"], horizontal=True, key="rk_g")
category_label = c2.selectbox("Ranking", list(ranks.CATEGORIES), key="rk_c")
format_label = c3.selectbox("Format", list(ranks.FORMATS), key="rk_f")
women = competition == "Women"
category, fmt = ranks.CATEGORIES[category_label], ranks.FORMATS[format_label]

frame, source = None, ""
if get_settings().has_api_key:
    try:
        frame, source = load_ranking(category, fmt, women), "Live from the Cricbuzz API"
    except Exception as exc:  # noqa: BLE001
        show_error(exc, "Could not load live rankings")
else:
    caution(
        "Rankings come from the Cricbuzz API. Add your RAPIDAPI_KEY to the .env file (see README) and restart the app. Showing the last saved copy if there is one.",
        "API KEY MISSING",
    )
if frame is None or frame.empty:
    try:
        frame, fetched = ranks.latest_snapshot(category, fmt, women)
        source = f"Last saved copy from {fetched}" if fetched else ""
    except CricbuzzError as exc:
        show_error(exc, "Could not read the saved copy")
        frame = None
if frame is not None and not frame.empty:
    note(source)
    render_table(frame, max_height=600)
    top = frame.dropna(subset=["Rating"]).head(15)
    if not top.empty:
        color = (
            "Country"
            if "Country" in top.columns
            and top["Country"].astype(str).str.len().gt(0).any()
            else None
        )
        show_chart(
            px.bar(
                top,
                x="Name",
                y="Rating",
                color=color,
                title=f"Top {len(top)} - {competition}'s {category_label} ({format_label})",
            ),
            key=f"rk_{category}_{fmt}_{women}",
        )
else:
    st.info("No ranking data available yet.")
end_page()
