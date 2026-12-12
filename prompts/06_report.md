# Stage 6 – Score and report

1. Run `python -m src.score --date <date>` to combine fit, quality, feasibility, risk and
   cost with the brief's weights into `data/processed/<date>/decision_matrix.csv`.
2. Update the Claude Sheet "LFC decision matrix" from that file (one tab per role,
   weights in editable cells).
3. Update the Dashboard artifact: ranking per role and a radar of each finalist against
   the anchor profile.
4. Write `reports/<date>.md`:
   - Five-line summary.
   - Shortlist per role (max 5) with fit, quality, fee estimate, stance, confidence.
   - Change log since the previous report: who entered, left or moved, and why.
   - Red team: the strongest case against each top-3 player.
   - Video checklist per finalist: comes short, drops off, time to pressing target,
     deceleration and turn, play under pressure.
   - Issues: blocked sources, missing fields, proxy-heavy scores.
5. Commit everything with message `run: <date>` and push.
