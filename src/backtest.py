"""Stage 3: check that anchors rank near the top of their own role."""
from __future__ import annotations

import argparse

import pandas as pd


def anchor_percentiles(ranked: pd.DataFrame, anchors: list[str]) -> pd.DataFrame:
    ranked = ranked.reset_index(drop=True)
    n = len(ranked)
    rows = []
    for a in anchors:
        hit = ranked.index[ranked["player"] == a]
        if len(hit) == 0:
            rows.append({"anchor": a, "rank": None, "top_pct": None, "pass": False})
            continue
        rank = int(hit[0]) + 1
        top_pct = round(100 * rank / n, 1)
        rows.append({"anchor": a, "rank": rank, "top_pct": top_pct, "pass": top_pct <= 10})
    return pd.DataFrame(rows)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--rankings", required=True, help="rankings_<role>.csv from last season")
    ap.add_argument("--anchors", nargs="+", required=True)
    args = ap.parse_args()
    print(anchor_percentiles(pd.read_csv(args.rankings), args.anchors).to_string(index=False))
