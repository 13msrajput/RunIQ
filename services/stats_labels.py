"""Labels for the Cricbuzz career leaderboards (label -> ``statsType`` value) and the format filter."""

from __future__ import annotations

TOP_STATS_TYPES = {
    "Most runs": "mostRuns",
    "Highest score": "highestScore",
    "Highest batting average": "highestAvg",
    "Highest strike rate": "highestSr",
    "Most hundreds": "mostHundreds",
    "Most fifties": "mostFifties",
    "Most nineties": "mostNineties",
    "Most fours": "mostFours",
    "Most sixes": "mostSixes",
    "Most wickets": "mostWickets",
    "Best bowling in an innings": "bestBowlingInnings",
    "Most five-wicket hauls": "mostFiveWickets",
    "Lowest bowling average": "lowestAvg",
    "Lowest economy": "lowestEcon",
    "Lowest strike rate": "lowestSr",
}
MATCH_TYPE_IDS = {
    "All formats": None,
    "Test": 1,
    "ODI": 2,
    "T20I": 3,
}  # Cricbuzz matchType ids (optional filter)
