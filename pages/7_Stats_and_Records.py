"""Stats - career leaderboards (most runs, most sixes, most wickets ...) straight from the Cricbuzz API."""

from __future__ import annotations

import plotly.express as px  # charts
import streamlit as st  # UI

from config import get_settings  # key status
from services.stats_labels import MATCH_TYPE_IDS, TOP_STATS_TYPES  # label -> API value
from utils import api_cache  # cached API calls
from utils.theme import (
    caution,
    note,
    page_title,
    render_table,
    section,
    show_chart,
)  # UI helpers
from utils.ui_helpers import end_page, setup_page, show_error  # shared helpers

setup_page("Stats")
page_title("Stats & Records", "Career leaderboards from the Cricbuzz API", "bar-chart")

if not get_settings().has_api_key:
    caution(
        "Statistics come from the Cricbuzz API. Add your RAPIDAPI_KEY to the .env file (see README) and restart the app.",
        "API KEY MISSING",
    )
    end_page()
    st.stop()

c1, c2 = st.columns(2)
label = c1.selectbox("Leaderboard", list(TOP_STATS_TYPES), key="api_top")
format_label = c2.selectbox("Format", list(MATCH_TYPE_IDS), key="api_top_fmt")
match_type = MATCH_TYPE_IDS[format_label]

try:
    result = api_cache.top_stats(TOP_STATS_TYPES[label], match_type)
except Exception as exc:  # noqa: BLE001
    show_error(exc, "Could not load the leaderboard")
    end_page()
    st.stop()

section(f"{label} - {format_label}", "trophy")
table = result.table
if table.empty:
    st.warning(
        "The API returned no table for this leaderboard / format. Try another selection."
    )
else:
    render_table(table, max_height=620)
    numeric = [
        c for c in table.select_dtypes("number").columns if "id" not in str(c).lower()
    ]
    text_cols = [
        c for c in table.columns if c not in numeric and "id" not in str(c).lower()
    ]
    if numeric and text_cols:
        show_chart(
            px.bar(
                table.head(12),
                x=text_cols[0],
                y=(
                    numeric[-1]
                    if len(numeric) > 1 and "avg" not in str(numeric[-1]).lower()
                    else numeric[0]
                ),
                title=f"{label} - top 12",
            ),
            key=f"top_{label}_{format_label}",
        )
note(
    "Figures come straight from the Cricbuzz API; the available leaderboards are the ones the API offers."
)
with st.expander("Technical details (raw API response)"):
    st.code(result.raw_excerpt, language="json")
end_page()
