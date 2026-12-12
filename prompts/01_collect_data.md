# Stage 1 – Collect data

Goal: a dated snapshot of current-season per-90 tables for every league in the brief.

1. Create `data/raw/<YYYY-MM-DD>/`.
2. For each league in `config/brief.yaml`, use Claude in Chrome to open the FBref
   league-wide player tables listed in `config/sources.yaml` (standard, passing,
   possession, defense, gca). Read each table and save it as
   `<league>_<table>.csv`, preserving FBref's column names.
   - Stay under `max_pages_per_run`; wait `pace_seconds_between_pages` between pages.
   - If a page is blocked, rate-limited or asks for verification, stop that league,
     note it in `data/raw/<date>/COLLECTION_ISSUES.md`, and continue with the next.
3. If the owner attached CSVs instead, copy them into the same folder and skip browsing.
4. For method testing only, pull StatsBomb open data with statsbombpy from GitHub.
5. Write `data/raw/<date>/MANIFEST.md`: league, table, rows, source URL, time collected.
6. Sanity checks before moving on: every league has all five tables; row counts are
   within 20% of the previous snapshot; no duplicated player-team rows.

Never invent or fill missing values. Missing data is reported, not estimated.
