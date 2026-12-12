"""Build per-90 player features from StatsBomb open event data.

Coordinates: StatsBomb pitch is 120 x 80, attacking left to right.
Features use the names in config/roles.yaml where an equivalent exists;
several are proxies and are marked as such in FEATURE_NOTES.
"""
from __future__ import annotations

import argparse
import json
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd
import requests

RAW = "https://raw.githubusercontent.com/statsbomb/open-data/master/data"
CACHE = Path("data/raw/statsbomb")

COMPETITIONS = {  # name: (competition_id, season_id)
    "euro2024": (55, 282),
    "copa2024": (223, 282),
    "afcon2023": (1267, 107),
}

FEATURE_NOTES = {
    "receptions_between_lines_p90": "proxy: receptions in central zone x 80-102, y 18-62",
    "sca_p90": "proxy: shot assists + goal assists only",
    "aggressive_actions_mid_third_p90": "pressures + tackles + interceptions at x 40-80",
}

POSITION_GROUP = {
    "Goalkeeper": "GK",
    "Right Center Back": "CB", "Left Center Back": "CB", "Center Back": "CB",
    "Right Back": "FB", "Left Back": "FB", "Right Wing Back": "WB", "Left Wing Back": "WB",
    "Right Defensive Midfield": "DM", "Left Defensive Midfield": "DM", "Center Defensive Midfield": "DM",
    "Right Center Midfield": "CM", "Left Center Midfield": "CM", "Center Midfield": "CM",
    "Right Midfield": "W", "Left Midfield": "W", "Right Wing": "W", "Left Wing": "W",
    "Right Attacking Midfield": "AM", "Left Attacking Midfield": "AM", "Center Attacking Midfield": "AM",
    "Right Center Forward": "FW", "Left Center Forward": "FW", "Center Forward": "FW",
    "Secondary Striker": "FW",
}


def fetch(path: str) -> list | dict:
    local = CACHE / path
    if local.exists():
        return json.loads(local.read_text())
    local.parent.mkdir(parents=True, exist_ok=True)
    for attempt in range(6):
        r = requests.get(f"{RAW}/{path}", timeout=120)
        if r.status_code != 429:
            break
        time.sleep(int(r.headers.get("Retry-After", 0)) or 10 * (attempt + 1))
    r.raise_for_status()
    local.write_text(r.text)
    return r.json()


def progressive(sx: float, ex: float) -> bool:
    d = ex - sx
    if sx < 60 and ex < 60:
        return d >= 30
    if sx < 60 <= ex:
        return d >= 15
    return d >= 10


def match_minutes(events: list) -> dict:
    """Minutes per player from starting XIs and substitutions."""
    end = max(e["minute"] + e["second"] / 60 for e in events)
    on, off = {}, {}
    for e in events:
        t = e["type"]["name"]
        if t == "Starting XI":
            for p in e["tactics"]["lineup"]:
                on[p["player"]["id"]] = 0.0
        elif t == "Substitution":
            m = e["minute"] + e["second"] / 60
            off[e["player"]["id"]] = m
            on[e["substitution"]["replacement"]["id"]] = m
        elif t in ("Bad Behaviour", "Foul Committed"):
            card = (e.get("bad_behaviour") or e.get("foul_committed") or {}).get("card", {}).get("name", "")
            if card in ("Red Card", "Second Yellow"):
                off[e["player"]["id"]] = e["minute"] + e["second"] / 60
    return {p: off.get(p, end) - s for p, s in on.items()}


def process_match(match: dict, comp: str) -> tuple[dict, dict]:
    events = fetch(f"events/{match['match_id']}.json")
    mins = match_minutes(events)
    # possession share by completed-pass count, for possession adjustment
    passes = defaultdict(int)
    for e in events:
        if e["type"]["name"] == "Pass" and "outcome" not in e.get("pass", {}):
            passes[e["team"]["name"]] += 1
    tot = sum(passes.values()) or 1
    stats: dict = defaultdict(lambda: defaultdict(float))
    meta: dict = {}
    for e in events:
        if "player" not in e:
            continue
        pid, team, t = e["player"]["id"], e["team"]["name"], e["type"]["name"]
        loc = e.get("location") or [None, None]
        x, y = loc[0], loc[1]
        s = stats[pid]
        meta.setdefault(pid, {"player": e["player"]["name"], "team": team, "competition": comp})
        if "position" in e:
            s["pos_" + POSITION_GROUP.get(e["position"]["name"], "OTHER")] += 1
        s["_opp_share"] = 1 - passes[team] / tot
        if t == "Pressure":
            s["pressures"] += 1
            if e.get("counterpress"):
                s["counterpressures"] += 1
            if x is not None and x >= 60:
                s["pressures_att_half"] += 1
            if x is not None and 40 <= x < 80:
                s["aggr_mid"] += 1
        elif t == "Ball Recovery" and not e.get("ball_recovery", {}).get("recovery_failure"):
            s["recoveries"] += 1
            if x is not None and x >= 40:
                s["recoveries_mid_att"] += 1
            if x is not None and x >= 80:
                s["recoveries_att"] += 1
        elif t == "Duel" and e.get("duel", {}).get("type", {}).get("name") == "Tackle":
            if e["duel"].get("outcome", {}).get("name") in ("Won", "Success", "Success In Play", "Success Out"):
                s["tkl_int"] += 1
                if x is not None and 40 <= x < 80:
                    s["aggr_mid"] += 1
        elif t == "Interception" and e.get("interception", {}).get("outcome", {}).get("name") in ("Won", "Success", "Success In Play", "Success Out"):
            s["tkl_int"] += 1
            if x is not None and x >= 60:
                s["interceptions_high"] += 1
            if x is not None and 40 <= x < 80:
                s["aggr_mid"] += 1
        elif t == "Ball Receipt*" and "ball_receipt" not in e:
            if e.get("under_pressure"):
                s["receptions_under_pressure"] += 1
            if x is not None and 80 <= x <= 102 and 18 <= y <= 62:
                s["receptions_between_lines"] += 1
        elif t == "Pass":
            p = e["pass"]
            ok = "outcome" not in p
            ex = p["end_location"][0]
            if e.get("under_pressure"):
                s["passes_up"] += 1
                s["passes_up_ok"] += ok
            if p.get("length", 0) >= 35:
                s["long_att"] += 1
                s["long_ok"] += ok
            if ok and x is not None and progressive(x, ex):
                s["progressive_passes"] += 1
                if "recipient" in p:
                    stats[p["recipient"]["id"]]["progressive_receptions"] += 1
            if ok and x is not None and x < 80 <= ex:
                s["passes_final_third"] += 1
            if p.get("shot_assist") or p.get("goal_assist"):
                s["sca"] += 1
        elif t == "Carry":
            ex = e["carry"]["end_location"][0]
            if x is not None and progressive(x, ex):
                s["progressive_carries"] += 1
    for pid, m in mins.items():
        stats[pid]["minutes"] += m
    return stats, meta


def build(comps: list[str], workers: int = 2) -> pd.DataFrame:
    jobs = []
    for comp in comps:
        cid, sid = COMPETITIONS[comp]
        for m in fetch(f"matches/{cid}/{sid}.json"):
            jobs.append((m, comp))
    totals: dict = defaultdict(lambda: defaultdict(float))
    meta: dict = {}
    opp = defaultdict(list)
    with ThreadPoolExecutor(workers) as ex:
        for stats, mt in ex.map(lambda j: process_match(*j), jobs):
            for pid, s in stats.items():
                for k, v in s.items():
                    if k == "_opp_share":
                        opp[pid].append(v)
                    else:
                        totals[pid][k] += v
            meta.update(mt)
    rows = []
    for pid, s in totals.items():
        if pid not in meta or s.get("minutes", 0) <= 0:
            continue
        m90 = s["minutes"] / 90
        pos_counts = {k[4:]: v for k, v in s.items() if k.startswith("pos_")}
        opp_share = sum(opp[pid]) / len(opp[pid]) if opp[pid] else 0.5
        padj = 0.5 / max(opp_share, 0.2)
        rows.append({
            "player_id": pid, **meta[pid],
            "pos": max(pos_counts, key=pos_counts.get) if pos_counts else "OTHER",
            "minutes": round(s["minutes"]),
            "pressures_p90": s["pressures"] / m90,
            "counterpressures_p90": s["counterpressures"] / m90,
            "pressures_att_half_p90": s["pressures_att_half"] / m90,
            "recoveries_p90": s["recoveries"] / m90,
            "recoveries_mid_att_third_p90": s["recoveries_mid_att"] / m90,
            "recoveries_att_third_p90": s["recoveries_att"] / m90,
            "tkl_int_padj_p90": s["tkl_int"] / m90 * padj,
            "interceptions_high_p90": s["interceptions_high"] / m90,
            "aggressive_actions_mid_third_p90": s["aggr_mid"] / m90,
            "progressive_receptions_p90": s["progressive_receptions"] / m90,
            "receptions_under_pressure_p90": s["receptions_under_pressure"] / m90,
            "receptions_between_lines_p90": s["receptions_between_lines"] / m90,
            "pass_cmp_under_pressure_pct": s["passes_up_ok"] / s["passes_up"] if s["passes_up"] else None,
            "progressive_passes_p90": s["progressive_passes"] / m90,
            "progressive_carries_p90": s["progressive_carries"] / m90,
            "passes_final_third_p90": s["passes_final_third"] / m90,
            "long_pass_cmp_pct": s["long_ok"] / s["long_att"] if s["long_att"] else None,
            "sca_p90": s["sca"] / m90,
        })
    return pd.DataFrame(rows)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--comps", nargs="+", default=list(COMPETITIONS))
    ap.add_argument("--out", default="data/processed/statsbomb_intl/player_features.csv")
    args = ap.parse_args()
    df = build(args.comps)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(args.out, index=False)
    print(f"{len(df)} players -> {args.out}")
