# LFC January Scouting Pipeline

Data-driven shortlist of January 2027 signings for Liverpool that fit Andoni Iraola's
Bournemouth-style hybrid press and high-movement possession game.

Claude runs the pipeline end to end. The owner (Brosso) signs off at four checkpoints:
board brief, back-test, each run's report, and video of the finalists.

PRD: https://claude.ai/artifact/CtkDT1GkxP4X5Jh3PUrR6P

## How it works

1. **Collect** – FBref per-90 tables for 7 leagues (via Claude in Chrome or attached CSVs),
   StatsBomb open data from GitHub for method testing.
2. **Prepare** – 900-minute floor, per-90, possession adjustment, shrinkage, z-scores within position.
3. **Model** – GMM role clusters, cosine similarity to Bournemouth anchor profiles, quality ranking.
4. **Validate** – back-test: anchors must rank in the top 10% of their own role.
5. **Feasibility** – contract, fee, wages, selling stance, work permit, injuries (all sourced).
6. **Intel** – targeted reads of reporters, local outlets and forums, every claim tiered 1–4.
7. **Report** – decision matrix, dashboard, run report with change log and red-team notes.

## Layout

```
config/      board brief, role profiles, sources and tiers
prompts/     the prompts Claude runs at each stage + the scheduled-run prompt
src/         Python pipeline (prepare, similarity, backtest, score)
data/raw/    dated snapshots of downloaded tables (git-ignored by default)
data/        intel_log.csv and processed outputs
reports/     one markdown report per run
```

## Quick start

```bash
pip install -r requirements.txt
python -m src.pipeline --brief config/brief.yaml --data data/raw/2026-12-15
```

## Limits

No tracking data, medicals or agent information. Movement traits are proxied from event
data and confirmed by video. The output is a reasoned shortlist, not a decision.
