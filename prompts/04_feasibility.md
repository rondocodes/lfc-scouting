# Stage 4 – Feasibility (top 10 per role)

For each player, find and record in `data/processed/<date>/feasibility.csv`:

| field | rule |
| --- | --- |
| contract_expiry | from a contract database or club source |
| release_clause | only if reported by a tier 1–2 source |
| est_fee_range_gbp | from market value plus reported asking prices; label as estimate |
| est_weekly_wage_gbp | from a wage database; label as estimate |
| club_stance | seller / reluctant / not selling mid-season, with the source |
| work_permit_risk | low / medium / high, with the reason |
| homegrown | yes / no |
| injuries_2y | days missed and main injuries |

Every row has `source_url` and `checked_on` per field. Use web search first, Claude in
Chrome where search cannot read the page. If a field cannot be found, write `unknown`.
Never estimate a fee from memory.

Drop players whose estimated fee or wage exceeds the brief's ceilings by more than 25%,
and list them separately as "out of budget" rather than deleting them.
