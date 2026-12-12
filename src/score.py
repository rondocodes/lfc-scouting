"""Stage 6: combine fit, quality, feasibility, risk and cost into one score."""
from __future__ import annotations

import pandas as pd

INPUTS = ["fit", "quality", "feasibility", "risk", "cost"]


def minmax(s: pd.Series) -> pd.Series:
    rng = s.max() - s.min()
    return (s - s.min()) / rng if rng else s * 0


def overall(df: pd.DataFrame, weights: dict[str, float]) -> pd.DataFrame:
    out = df.copy()
    for c in INPUTS:
        out[f"{c}_01"] = minmax(out[c])
    out["score"] = sum(weights[c] * out[f"{c}_01"] for c in INPUTS)
    return out.sort_values("score", ascending=False)
