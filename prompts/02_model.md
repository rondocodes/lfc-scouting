# Stage 2 – Prepare and model

Run `python -m src.pipeline --brief config/brief.yaml --data data/raw/<date>`.

The pipeline must:
1. Merge tables per player-season; apply the minutes floor and age filter.
2. Convert to per 90; possession-adjust defensive actions to a 50% baseline.
3. Shrink rates toward the position mean, weight = minutes / (minutes + 900).
4. Z-score every feature within position.
5. Fit a Gaussian Mixture Model per position group to assign role probabilities.
6. For each role, build the anchor profile (mean of anchors' z-vectors, weighted by
   `config/roles.yaml`) and compute cosine fit for every player whose role probability
   is at least 0.3.
7. Compute quality (xT-style value if available, else the composite in the PRD) and
   apply the league multiplier.
8. Save `data/processed/<date>/rankings_<role>.csv` with fit, distance, quality,
   league, age, minutes.

If the anchors are not in this season's data (for example they moved league or have
too few minutes), use their last qualifying season and say so in the report.
