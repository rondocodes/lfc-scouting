"""Role clustering and cosine fit to anchor profiles."""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.mixture import GaussianMixture


def role_probabilities(df: pd.DataFrame, zcols: list[str], n_roles: int = 6, seed: int = 0) -> np.ndarray:
    X = df[zcols].fillna(0).to_numpy()
    gmm = GaussianMixture(n_components=n_roles, covariance_type="full", random_state=seed)
    gmm.fit(X)
    return gmm.predict_proba(X)


def anchor_profile(df: pd.DataFrame, anchors: list[str], zcols: list[str]) -> np.ndarray:
    rows = df[df["player"].isin(anchors)]
    missing = set(anchors) - set(rows["player"])
    if rows.empty:
        raise ValueError(f"No anchors found: {anchors}")
    if missing:
        print(f"warning: anchors not found this season: {sorted(missing)}")
    return rows[zcols].fillna(0).mean().to_numpy()


def cosine_fit(df: pd.DataFrame, profile: np.ndarray, zcols: list[str], weights: np.ndarray) -> pd.DataFrame:
    X = df[zcols].fillna(0).to_numpy() * weights
    p = profile * weights
    num = X @ p
    den = np.linalg.norm(X, axis=1) * np.linalg.norm(p)
    out = df.copy()
    out["fit"] = np.where(den > 0, num / den, 0.0)
    out["distance"] = np.linalg.norm(X - p, axis=1)
    return out.sort_values("fit", ascending=False)
