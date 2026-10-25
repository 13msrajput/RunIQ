"""Players - live player profiles and career statistics from the Cricbuzz API."""

from __future__ import annotations

import pandas as pd  # profile table
import streamlit as st  # UI

from config import get_settings  # key status
from utils import api_cache  # cached API calls
from utils.theme import (
    caution,
    note,
    page_title,
    profile_header,
    render_table,
    section,
)  # UI helpers
from utils.ui_helpers import end_page, setup_page, show_error  # shared helpers

setup_page("Players")
page_title(
    "Players", "Live player profiles and career statistics from Cricbuzz", "user"
)

if not get_settings().has_api_key:
    caution(
        "Player profiles come from the Cricbuzz API. Add your RAPIDAPI_KEY to the .env file (see README) and restart the app.",
        "API KEY MISSING",
    )
    end_page()
    st.stop()

name = st.text_input(
    "Search player",
    placeholder="Type a name, e.g. Kohli, Bumrah, Mandhana and press Enter",
    key="p_api_name",
)
if not name.strip():
    st.info(
        "Search for any current or past player to see their profile and career batting / bowling statistics."
    )
    end_page()
    st.stop()

try:
    found = api_cache.player_search(name.strip())
except Exception as exc:  # noqa: BLE001 - show_error handles every case
    show_error(exc, "Search failed")
    end_page()
    st.stop()

if found.empty:
    st.warning("No players found. Try a different spelling or only the surname.")
    end_page()
    st.stop()

section(f"{len(found)} player(s) found", "users")
render_table(found.drop(columns=["Id"]), max_height=260)
labels = {
    f"{r.Name} · {r.Team} (#{r.Id})": int(r.Id) for r in found.itertuples() if r.Id
}
chosen = st.selectbox("Open a profile", list(labels), key="p_api_pick")
pid = labels[chosen]
try:
    info = api_cache.player_info(pid)
except Exception as exc:  # noqa: BLE001
    show_error(exc, "Could not load the profile")
    end_page()
    st.stop()

profile_header(
    info.get("Name", chosen.split(" · ")[0]),
    [
        " · ".join(
            x for x in (info.get("International team", ""), info.get("Role", "")) if x
        ),
        info.get("Born", ""),
        info.get("Birthplace", ""),
    ],
)
details = {k: v for k, v in info.items() if k not in ("Bio", "Name")}
if details:
    render_table(pd.DataFrame([details]), max_height=140)
if info.get("Bio"):
    section("Biography", "info")
    st.markdown(info["Bio"][:2500])

for kind, icon_name in (("batting", "bar-chart"), ("bowling", "target")):
    section(f"Career {kind}", icon_name)
    try:
        table = api_cache.player_table(pid, kind)
        render_table(
            table, empty_message=f"No {kind} statistics returned for this player."
        )
    except Exception as exc:  # noqa: BLE001
        show_error(exc, f"Could not load career {kind}")
note("All figures come straight from the Cricbuzz API.")
end_page()
