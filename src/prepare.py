"""Load, clean and standardise player tables."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

KEYS = ["player", "squad", "league"]
DEFENSIVE_COLS = ["tkl_int_p90", "pressures_p90", "recoveries_p90"]

# FBref exports differ by table; map raw column names to pipeline names here.
# TODO: fill once the first real snapshot is collected (stage 1).
COLUMN_MAP: dict[str, str] = {
    "Player": "player",
    "Squad": "squad",
    "Comp": "league",
    "Pos": "pos",
    "Age": "age",
    "Min": "minutes",
}


def load_snapshot(folder: str | Path) -> pd.DataFrame:
    """Merge every CSV in a snapshot folder on player, squad and league."""
    frames = []
    for path in sorted(Path(folder).glob("*.csv")):
        df = pd.read_csv(path).rename(columns=COLUMN_MAP)
        if "league" not in df.columns:
            df["league"] = path.stem.split("_")[0]
        frames.append(df)
    if not frames:
        raise FileNotFoundError(f"No CSVs in {folder}")
    merged = frames[0]
    for df in frames[1:]:
        new = [c for c in df.columns if c not in merged.columns or c in KEYS]
        merged = merged.merge(df[new], on=[k for k in KEYS if k in df.columns], how="left")
    return merged


def apply_filters(df: pd.DataFrame, min_minutes: int, age_min: int, age_max: int) -> pd.DataFrame:
    age = pd.to_numeric(df["age"].astype(str).str.split("-").str[0], errors="coerce")
    keep = (df["minutes"] >= min_minutes) & age.between(age_min, age_max)
    return df.loc[keep].assign(age=age[keep])


def possession_adjust(df: pd.DataFrame, team_possession: pd.Series) -> pd.DataFrame:
    """Scale defensive actions to a 50% possession baseline (sigmoid-free linear version)."""
    out = df.copy()
    opp_share = 1 - out["squad"].map(team_possession).fillna(0.5)
    factor = 0.5 / opp_share.clip(lower=0.2)
    for col in DEFENSIVE_COLS:
        if col in out:
            out[col.replace("_p90", "_padj_p90")] = out[col] * factor
    return out


def shrink(df: pd.DataFrame, features: list[str], prior_minutes: int = 900) -> pd.DataFrame:
    """Pull rates toward the position mean; weight grows with minutes."""
    out = df.copy()
    w = out["minutes"] / (out["minutes"] + prior_minutes)
    for f in features:
        pos_mean = out.groupby("pos")[f].transform("mean")
        out[f] = w * out[f] + (1 - w) * pos_mean
    return out


def zscore_within_position(df: pd.DataFrame, features: list[str]) -> pd.DataFrame:
    out = df.copy()
    for f in features:
        g = out.groupby("pos")[f]
        out[f"z_{f}"] = (out[f] - g.transform("mean")) / g.transform("std").replace(0, np.nan)
    return out
