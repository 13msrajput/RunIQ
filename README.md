<div align="center">

# RunIQ

**Live Scores, Real Match Statistics and SQL Analytics for International Cricket**

An end-to-end cricket analytics project that loads real ball-by-ball data for every international Test, ODI and T20I (men's and women's) into a SQL database, adds live scores, rankings, player profiles and news from the Cricbuzz API, and serves everything through a Cricbuzz-inspired Streamlit app with a dark / light theme toggle.

**[Live App →](https://runiqlive.streamlit.app)**

</div>

---

## Overview

This project combines two data sources into one app:

1. **Real history** - every international Test, ODI and T20I, men's **and** women's, ball by ball, from [Cricsheet](https://cricsheet.org), stored in a relational SQL database (13 tables, indexes, views).
2. **Live data** - live / recent / upcoming matches, scorecards, commentary, ICC rankings, career leaderboards, player profiles and news from the **Cricbuzz Cricket API** (RapidAPI, with your own key).

On top of that it provides the **25 SQL analytics questions** from the project brief, a validated **CRUD** module, charts, and an API-to-SQL sync. Everything is served through a multi-page Streamlit app with the RunIQ logo embedded in code.

---

## Pages & Features

| Page | Data source | What it does |
|---|---|---|
| **Home** | API + DB | live / recent match strip, data status cards, most successful teams, top run scorers, latest news |
| **Matches** | API + DB | Live / Recent / Upcoming (men, women, international, league, domestic), a full archive of every stored match, *Save to database* |
| **Match Centre** | API + DB | full scorecard (batting, bowling, extras, fall of wickets, did-not-bat), worm / Manhattan / run-rate charts, squads, live commentary |
| **Series** | API + DB | every stored series with top run scorers and wicket takers; current and upcoming series from the API |
| **Teams** | DB + API | record by format, recent results, active squad, head-to-head, Cricbuzz team lists and fixtures |
| **Players** | API | search any current or past player; Cricbuzz profile, biography, career batting and bowling tables |
| **Rankings** | API (+ saved copy) | official ICC batting / bowling / all-rounder / team rankings, men and women, all formats |
| **Stats** | API | Cricbuzz career leaderboards (most runs, sixes, wickets, best figures ...) with a format filter |
| **News** | API | headlines and full stories |
| **SQL Analytics** | DB | the 25 questions (+ Q22B), SQL shown, CSV download, guarded custom-SQL box |
| **Insights** | DB | bar, line, pie, scatter, heat-map and player-comparison charts |
| **Manage Data** | DB | validated create / read / update / delete for players, matches, career stats and venues |
| **Data & Settings** | - | one-click import of real data, API key check and endpoint test, API-to-SQL sync, licences |

---

## Data Pipeline

Cricsheet publishes one JSON file per match. The importer (`services/cricsheet_importer.py`) turns those files into relational data:

| Step | Action |
|---|---|
| 1 | Downloaded `tests_json.zip`, `odis_json.zip` and `t20s_json.zip` from cricsheet.org (each contains men's and women's matches); cached in `data/cricsheet/` |
| 2 | Kept only **international** matches in the official formats (Test, ODI, T20I); club, league and unofficial matches are ignored |
| 3 | Skipped matches that are already stored, so re-importing is safe (idempotent) |
| 4 | Parsed every delivery: batter, bowler, non-striker, runs, extras, wickets and fielders |
| 5 | Aggregated deliveries into **innings** (total, wickets, legal balls, extras, runs per over, fall of wickets) |
| 6 | Built per-match **batting** (runs, balls faced excluding wides, 4s, 6s, dismissal, batting order by arrival at the crease), **bowling** (legal balls, runs conceded, wickets credited to the bowler, maidens) and **fielding** (catches, stumpings, run-outs) |
| 7 | Wrote matches in batches of 200 per transaction; if a batch fails it is retried match by match so one odd file cannot block the rest |
| 8 | Derived each player's main team, playing role and active flag, each venue's country and approximate capacity, and series dates |
| 9 | Rebuilt **career statistics** per player and format |

**Result:** Cricsheet's downloads page lists roughly 9,900 Test, ODI and T20I matches (men's and women's, as of October 2026, excluding the few hundred it withholds). Your database size depends on the day you import and the filters you choose (`--since-year`, `--formats`, `--gender`).

---

## Database Design

| Table | Purpose |
|---|---|
| `teams`, `venues`, `players`, `series` | reference data (men's and women's teams are separate rows) |
| `matches` | one row per match: teams, venue, toss, winner, margin, result, player of the match |
| `innings`, `match_players` | one row per innings / squad member |
| `batting_performances`, `bowling_performances`, `fielding_performances` | per-match player figures |
| `player_career_stats` | per player and format summary (rebuilt after every import) |
| `ranking_snapshots`, `api_sync_log` | data saved from the Cricbuzz API |

Views: `vw_match_results`, `vw_player_batting_summary`. See [`documentation/DATABASE_DESIGN.md`](documentation/DATABASE_DESIGN.md) for the ER diagram, constraints, indexes and normalisation notes. The code is database agnostic (SQLAlchemy); change `DATABASE_URL` for PostgreSQL or MySQL (only SQLite was tested).

---

## Live Data (Cricbuzz API)

The client (`api/cricbuzz_client.py`) is built to survive real-world API behaviour:

- **Timeouts and retries** with back-off for HTTP 429 and 5xx; every failure becomes a friendly message (`APIAuthError`, `APIRateLimitError`, `APIError`).
- **Route fallback:** each logical endpoint has several candidate routes in `api/endpoints.py` (older `/matches/v1/...` style and newer `/matches/...` style); the first that works is remembered.
- **Scorecards:** live route first, then the historical route, then - if Cricbuzz has nothing - the scorecard from the stored match history.
- **Caching** with `st.cache_data` to protect your RapidAPI quota, plus **ranking snapshots** saved to the database so the last known rankings still show offline.
- **API-to-SQL sync:** *Save to database* stores live / recent / upcoming national-team matches; a match that Cricsheet already has is linked, not duplicated.
- **Self-test:** `python -m scripts.check_api` (or *Data & Settings -> Test all endpoints*) reports which endpoints work for your plan.

---

## SQL Analytics

The 25 questions from the project brief (plus a venue-level companion to Q22) run directly on the real match data:

| # | Level | Business question | SQL concepts practised |
|---|---|---|---|
| Q1 | Beginner | Indian players | SELECT, JOIN, WHERE, ORDER BY, COALESCE |
| Q2 | Beginner | Matches in last 30 days | Multiple JOINs to the same table (aliases), date filter, ORDER BY DESC |
| Q3 | Beginner | Top 10 ODI run scorers | JOIN, WHERE, ORDER BY, LIMIT |
| Q4 | Beginner | Large venues (50,000+) | WHERE with comparison, ORDER BY |
| Q5 | Beginner | Wins per team | GROUP BY, COUNT, JOIN |
| Q6 | Beginner | Players per role | GROUP BY, COUNT |
| Q7 | Beginner | Highest score per format | Correlated subquery, MAX |
| Q8 | Beginner | Series starting in 2024 | Date range filter (sargable) |
| Q9 | Intermediate | All-rounders 1000+ runs and 50+ wickets | Multiple conditions, JOIN |
| Q10 | Intermediate | Last 20 completed matches | LEFT JOIN, COALESCE, LIMIT |
| Q11 | Intermediate | Performance across formats | Conditional aggregation (CASE), HAVING, NULLIF |
| Q12 | Intermediate | Home vs away wins | CTE, UNION ALL, conditional aggregation |
| Q13 | Intermediate | 100+ partnerships (consecutive batsmen) | Self-join on position + 1 |
| Q14 | Intermediate | Bowling at venues | CTE, HAVING, average of per-match ratios |
| Q15 | Intermediate | Close-match performers | CTE, CASE in aggregates |
| Q16 | Intermediate | Yearly batting trend (since 2020) | GROUP BY two columns, HAVING |
| Q17 | Advanced | Toss advantage | Conditional aggregation, UNION ALL |
| Q18 | Advanced | Most economical limited-overs bowlers | CTE, aggregation over balls, HAVING |
| Q19 | Advanced | Most consistent batsmen | STDDEV aggregate, filtering before grouping |
| Q20 | Advanced | Matches and batting average by format | Pivot with MAX(CASE ...), HAVING |
| Q21 | Advanced | Weighted player ranking per format | Chained CTEs, RANK() window function |
| Q22 | Advanced | Head-to-head (last 3 years) | CTE, normalising pairs with CASE, conditional AVG |
| Q22B | Advanced | Head-to-head by venue (companion to Q22) | CTE reuse, join of aggregates |
| Q23 | Advanced | Recent player form | ROW_NUMBER window, chained CTEs, CASE classification |
| Q24 | Advanced | Best batting partnerships | Self-join, normalising pairs, aggregation |
| Q25 | Advanced | Career trajectory (quarterly) | Multiple window functions (LAG, ROW_NUMBER, COUNT OVER), time-series logic |

---

## CRUD & Validation

*Manage Data* provides create, read, update and delete for **players, matches, career stats and venues**:

- every column has a validator (type, range, allowed values, dates not in the future)
- cross-field rules (a match needs two different teams of the same gender, a winner must be one of them, a victory margin needs a victory type ...)
- unknown columns are rejected; duplicates and foreign-key problems become friendly messages
- every write is a database transaction (commit or roll back); `match_year` and `match_quarter` stay in sync automatically
- the custom-SQL box accepts a single read-only `SELECT` / `WITH` statement only

---

## Derived Fields (Estimates)

Cricsheet does not provide everything an analytics app needs, so these fields are derived and labelled as estimates:

| Field | How it is derived |
|---|---|
| Player **main team** | the team the player appeared for most often |
| **Playing role** | Wicket-keeper: at least 3 stumpings (and 4 per 100 matches); Bowler: bowled in 55 %+ of matches; All-rounder: bowled in 30 %+ and bats at about position 8 or higher; otherwise Batsman |
| **Active** | played in the last two years |
| **Venue country** | city / venue lookup, else the team that appears in 70 %+ of the matches there |
| **Stadium capacity** | static, approximate list in `models/venue_reference.py` |
| **Batting position** | order of first appearance at the crease |

Cricsheet names players as "V Kohli" (initials + surname) and has no photos, birth dates or batting / bowling styles. See [`documentation/DATA_SOURCES.md`](documentation/DATA_SOURCES.md).

---

## Testing

```bash
pip install -r requirements-dev.txt
python -m pytest -q          # 128 tests
```

| Area | What is covered |
|---|---|
| Importer | ball-by-ball parsing rules (wides, no-balls, maidens, retired hurt, caught-and-bowled), outcomes, filters, idempotent re-import, download errors, data integrity |
| SQL | all 26 queries return rows; business rules in the results |
| Catalog and CRUD | scorecards add up, records, head-to-head, validation and cross-field rules |
| API | client errors and retries, route fallback, scorecard resolution, parsers, sync, rankings snapshots, endpoint probe |
| UI | every page renders in dark and light themes, with and without an API key, with a fake API, and with an empty database |

The importer and queries are tested on **simulated** Cricsheet-format files (`tests/cricsheet_fixture.py`); the simulator is test-only and never used by the app.

---

## Repository Structure

```
RunIQ/
├── main.py                    # Home page (entry point)
├── config.py                  # settings from environment variables / .env
├── requirements.txt           # runtime dependencies
├── requirements-dev.txt       # + pytest
├── .env.example               # template for secrets (copy to .env)
├── .gitignore
├── .streamlit/config.toml     # dark base theme
├── pages/                     # Matches, Match Centre, Series, Teams, Players, Rankings,
│                              # Stats, News, SQL Analytics, Insights, Manage Data, Data & Settings
├── api/                       # cricbuzz_client.py, endpoints.py
├── services/                  # cricsheet_importer, catalog_service, api_parsers, sync_service,
│                              # ranking_service, analytics_service, CRUD services, api_probe
├── models/                    # schema.py, views.py, constants.py, venue_reference.py
├── sql/                       # queries.py (25 questions), schema.sql
├── utils/                     # db_connection, theme, icons, branding (embedded logo), validators,
│                              # sql_guard, ui_helpers, api_cache, logger, exceptions
├── scripts/                   # import_cricsheet.py, check_api.py, export_sql.py
├── tests/                     # pytest suite and simulated fixtures
├── documentation/             # architecture, database design, data sources, API mapping,
│   └── screenshots/           # checklist, demo script, README images
├── data/                      # runiq.db and downloaded zips (git-ignored)
└── logs/                      # app.log (git-ignored)
```

---

## Running Locally

```bash
git clone https://github.com/13msrajput/RunIQ.git
cd RunIQ
python -m venv .venv
.venv\Scripts\activate            # Windows   (macOS / Linux: source .venv/bin/activate)
pip install -r requirements.txt
copy .env.example .env             # Windows   (macOS / Linux: cp .env.example .env)
python -m scripts.import_cricsheet # downloads and imports the real match history (first run: a few minutes)
streamlit run main.py
```

The app opens at **http://localhost:8501**. You can also skip the import command and press **Import real data from Cricsheet** on the *Data & Settings* page.

**Live data (optional):** subscribe to *Cricbuzz Cricket* on [rapidapi.com](https://rapidapi.com), put the key in `.env` as `RAPIDAPI_KEY=...` (same folder as `main.py`, no quotes), restart the app and run `python -m scripts.check_api`. Without a key the Archive, Teams, SQL, Insights and CRUD pages still work; the live pages explain what is missing.

Useful options:

```bash
python -m scripts.import_cricsheet --since-year 2015    # smaller and faster
python -m scripts.import_cricsheet --recent 7           # later: only matches added in the last 7 days
python -m scripts.import_cricsheet --zip tests_json.zip odis_json.zip t20s_json.zip   # files you downloaded yourself
```

---

## Tech Stack

- **Data / SQL:** pandas, SQLAlchemy (SQLite by default; PostgreSQL / MySQL ready), SQL window functions and CTEs
- **Live data:** requests (retries, route fallback), RapidAPI Cricbuzz Cricket API
- **Visualization:** plotly, custom HTML / CSS components, inline SVG icons and Material icons
- **App:** Streamlit multi-page app with dark / light themes
- **Quality:** pytest (128 tests), custom exception hierarchy, parameterised SQL, secrets via `.env`

---

## Known Limitations

- The first run needs internet access to download the Cricsheet files; Cricsheet may withhold some matches (for example Afghanistan's) and publishes new matches a few days after they are played.
- Cricbuzz API routes follow RapidAPI's documentation as known when this was written; if an endpoint returns HTTP 404 for your plan, run `python -m scripts.check_api` and adjust `api/endpoints.py`.
- League and domestic matches (IPL, BBL ...) appear live through the API but are not stored in the database.
- RunIQ is an independent project: it does not scrape cricbuzz.com and is not affiliated with Cricbuzz, the ICC or any cricket board.

---

## Data Sources & Licences

- **Match history:** [Cricsheet](https://cricsheet.org) - Open Data Commons Attribution License (ODC-By).
- **Live data:** Cricbuzz Cricket API by *Cricket API* via RapidAPI, used under RapidAPI's terms with your own key.
- **Icons:** Material Symbols (Apache 2.0, bundled with Streamlit) and a Feather / Lucide-style inline SVG set (MIT / ISC).

---

# Author

**MOHIT SINGH RAJPUT — AI/ML Engineer**

[![LinkedIn](https://img.shields.io/badge/LinkedIn-0077B5?style=flat-square&logo=linkedin&logoColor=white)](https://linkedin.com/in/13msrajput)
[![GitHub](https://img.shields.io/badge/GitHub-121011?style=flat-square&logo=github&logoColor=white)](https://github.com/13msrajput)
[![Kaggle](https://img.shields.io/badge/Kaggle-20BEFF?style=flat-square&logo=kaggle&logoColor=white)](https://www.kaggle.com/13msrajput)
[![LeetCode](https://img.shields.io/badge/LeetCode-181717?style=flat-square&logo=leetcode&logoColor=FFA116)](https://leetcode.com/u/13msrajput)
[![Email](https://img.shields.io/badge/Email-D14836?style=flat-square&logo=gmail&logoColor=white)](mailto:mohitsinghrajput1307@gmail.com)

---

<div align="center">

*If this project was useful, a ⭐ on the repository is appreciated.*

</div>