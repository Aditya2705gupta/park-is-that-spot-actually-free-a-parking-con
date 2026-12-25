"""The three test scenarios from PLAN.md, each different from the main data, plus a check that SQL and Python agree."""
import os
import random
import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))
import simulate as sim  # noqa: E402

HOURS = [11, 15, 19]


def lot(i, band, price, walk=3):
    return {"lot_id": f"X{i}", "band": band, "price_per_hour": price, "walk_min": walk}


def run(lots, occ_fn, n=3000, seed=7):
    """Play n trips at one destination under both policies. The estimate is learned from 400 earlier snapshots."""
    rng = random.Random(seed)
    snaps = [(l["lot_id"], 1, h, occ_fn(l, h, rng) >= sim.FULL_AT) for _ in range(400) for l in lots for h in HOURS]
    est = sim.estimate(snaps)
    res = {"today": [], "labels": []}
    for _ in range(n):
        h = rng.choice(HOURS)
        occ = {l["lot_id"]: occ_fn(l, h, rng) for l in lots}
        d = sim.draws(lots, rng)
        for p in res:
            res[p].append(sim.play(lots, occ, est, True, h, p, d))
    return res


def count(rows, outcome):
    return sum(r["outcome"] == outcome for r in rows)


def busy(l, h, rng):
    """Cheap lots are full most evenings; the dear lot rarely."""
    mean = {"X1": 0.70, "X2": 0.85, "X3": 0.95}[l["lot_id"]] + (0.06 if h == 19 else -0.15)
    return sim.occupancy(mean, rng)


def test_every_lot_live_needs_no_backup_hold():
    lots = [lot(1, "live", 60), lot(2, "live", 40), lot(3, "live", 20)]
    r = run(lots, busy)
    assert count(r["labels"], "backup_hold") == 0
    full_today = len(r["today"]) - count(r["today"], "parked")
    full_labels = len(r["labels"]) - count(r["labels"], "parked")
    assert full_labels < 0.5 * full_today          # only lots that fill during the drive are left


def test_no_lot_ever_fills_means_no_wasted_trips():
    lots = [lot(1, "live", 60), lot(2, "confirmed", 40), lot(3, "listed", 20)]
    r = run(lots, lambda l, h, rng: 0.5)
    for p in r:
        assert count(r[p], "parked") == len(r[p])
        assert sum(x["wasted_min"] for x in r[p]) == 0
    assert [x["lot_id"] for x in r["today"]] == [x["lot_id"] for x in r["labels"]]   # labels change nothing


def test_destination_without_live_lot_has_no_backup_hold_but_fewer_searches():
    lots = [lot(1, "confirmed", 60), lot(2, "listed", 40), lot(3, "listed", 20)]
    r = run(lots, busy)
    assert count(r["labels"], "backup_hold") == 0
    assert count(r["labels"], "searched") < count(r["today"], "searched")


def test_estimate_is_share_full():
    est = sim.estimate([("A", 1, 19, 1), ("A", 1, 19, 0), ("A", 1, 19, 1), ("A", 0, 19, 0)])
    assert est[("A", 1, 19)] == pytest.approx(2 / 3)
    assert est[("A", 0, 19)] == 0


@pytest.mark.skipif(not os.environ.get("DATABASE_URL") and not (Path(__file__).parent.parent / ".env").exists(),
                    reason="needs DATABASE_URL (Neon)")
def test_sql_matches_python():
    from generate_dataset import generate
    from helpers import load, run as run_sql
    generate()
    load()
    o = pd.read_csv(Path(__file__).parent.parent / "data" / "outcomes.csv")
    sql = run_sql("policy_compare").set_index("policy")
    for p, g in o.groupby("policy"):
        assert float(sql.loc[p, "wasted_trips_per_1k"]) == pytest.approx(1000 * (g.outcome == "searched").mean(), abs=0.05)
