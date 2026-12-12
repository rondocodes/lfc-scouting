"""Run stage 2: prepare data and rank players per role."""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import yaml

from . import prepare, similarity


def run(brief_path: str, data_dir: str, roles_path: str = "config/roles.yaml") -> dict:
    brief = yaml.safe_load(Path(brief_path).read_text())
    roles = yaml.safe_load(Path(roles_path).read_text())
    if not brief.get("approved"):
        raise SystemExit("Board brief not approved (checkpoint 1). Stopping.")

    f = brief["filters"]
    df = prepare.load_snapshot(data_dir)
    df = prepare.apply_filters(df, f["min_minutes"], f["age_min"], f["age_max"])

    out_dir = Path("data/processed") / Path(data_dir).name
    out_dir.mkdir(parents=True, exist_ok=True)
    results = {}
    for role in brief["roles_priority"]:
        spec = roles[role]
        feats = [c for c in spec["features"] if c in df.columns]
        missing = set(spec["features"]) - set(feats)
        if missing:
            print(f"{role}: features missing from data, skipped: {sorted(missing)}")
        pool = df[df["pos"].astype(str).str.contains("|".join(spec["positions"]), na=False)]
        pool = prepare.shrink(pool, feats)
        pool = prepare.zscore_within_position(pool, feats)
        zcols = [f"z_{c}" for c in feats]
        weights = np.array([spec["features"][c] for c in feats])
        profile = similarity.anchor_profile(pool, spec["anchors"], zcols)
        ranked = similarity.cosine_fit(pool, profile, zcols, weights)
        ranked.to_csv(out_dir / f"rankings_{role}.csv", index=False)
        results[role] = ranked
    return results


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--brief", default="config/brief.yaml")
    ap.add_argument("--data", required=True)
    args = ap.parse_args()
    run(args.brief, args.data)
