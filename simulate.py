"""The parking world and the two policies.

occupancy: how full a lot is in a given hour (share of spaces taken). A driver finds no space at FULL_AT or above.
estimate:  the fullness estimate shown on non-live lots: the share of the last 4 weeks' hourly snapshots that were
           full, by lot, weekday/weekend and hour. A frequency table, so anyone can audit it.
play:      one parking trip under one policy.
  today:   the lot card shows price and distance only. The driver picks on price and walk, drives, and finds out.
  labels:  every card says how fresh its availability is. Live lots (sensor, FASTag or boom-barrier feed) show the
           real state, so a full live lot is skipped. Non-live lots (recently confirmed or listed) show the estimate,
           and the driver weighs it. If a non-live lot is full on arrival and a live lot at the same destination has
           space, the free 15-minute backup hold sends the driver there.

Every rate below is an assumption (synthetic), not Park+ data.
"""
import math
import random

FULL_AT = 0.96                 # occupancy at which a driver finds no space
HOURS = range(8, 23)           # 8 am to 10 pm
BAND_OFFSET = {"live": -0.04, "confirmed": 0.02, "listed": 0.10}   # cheaper, unmanaged lots fill first
LOT_SD, DAY_SD, HOUR_SD = 0.03, 0.06, 0.05
DRIFT_SD = 0.03                # change in occupancy during the drive
# how a driver chooses (multinomial logit with these weights)
PRICE_WEIGHT = 1 / 20          # per rupee an hour
WALK_WEIGHT = 1 / 4            # per minute walked from the lot
RISK_WEIGHT = 3.0              # what "full every time at this hour" (estimate 1.0) is worth: about Rs 60 an hour
# what a full lot costs
SEARCH_MIN = (10, 25)          # minutes circling and driving to another lot, no help
HOLD_MIN = (3, 6)              # minutes to the held backup spot
FUEL_INR_PER_MIN = 2.5         # stop-start city driving
REPEAT_BASE = 0.50             # chance of another parking trip from the app within 30 days
REPEAT_MULT = {"parked": 1.0, "backup_hold": 0.92, "searched": 0.60}


def _peak(h: int, centre: float, width: float) -> float:
    return math.exp(-((h - centre) / width) ** 2)


def base_occupancy(dest_type: str, hour: int, weekend: bool) -> float:
    """Mean occupancy of a typical lot at this kind of destination (before the band offset)."""
    if dest_type == "mall":
        return 0.32 + 0.46 * _peak(hour, 19, 3) + 0.18 * _peak(hour, 13.5, 2) + (0.12 if weekend else 0.0)
    if dest_type == "office":
        return 0.18 if weekend else 0.28 + 0.68 * _peak(hour, 13, 3.6)
    return 0.34 + 0.54 * _peak(hour, 19, 3) + (0.08 if weekend else 0.0)   # market or station area


def occupancy(mean: float, rng: random.Random) -> float:
    return min(1.0, max(0.02, mean + rng.gauss(0, HOUR_SD)))


def estimate(snapshots) -> dict:
    """snapshots: iterable of (lot_id, is_weekend, hour, is_full). Returns {(lot_id, is_weekend, hour): share full}."""
    n, full = {}, {}
    for lot, wk, h, f in snapshots:
        k = (lot, int(wk), int(h))
        n[k] = n.get(k, 0) + 1
        full[k] = full.get(k, 0) + int(f)
    return {k: full[k] / n[k] for k in n}


def draws(lots: list[dict], rng: random.Random) -> dict:
    """Random parts of one trip, shared by both policies so the comparison is like for like."""
    return {
        "noise": {l["lot_id"]: -math.log(-math.log(rng.random() or 1e-12)) for l in lots},   # Gumbel taste
        "drift": {l["lot_id"]: rng.gauss(0, DRIFT_SD) for l in lots},
        "search_min": round(rng.uniform(*SEARCH_MIN), 1),
        "hold_min": round(rng.uniform(*HOLD_MIN), 1),
    }


def play(lots: list[dict], occ: dict, est: dict, weekend: bool, hour: int, policy: str, d: dict) -> dict:
    """lots: the destination's lots (lot_id, band, price_per_hour, walk_min). occ: {lot_id: occupancy when the
    driver decides}. Returns the chosen lot, its band, the outcome, minutes lost and the repeat probability."""
    arrive = {l["lot_id"]: occ[l["lot_id"]] + d["drift"][l["lot_id"]] for l in lots}

    def utility(l):
        u = -l["price_per_hour"] * PRICE_WEIGHT - l["walk_min"] * WALK_WEIGHT + d["noise"][l["lot_id"]]
        if policy == "labels" and l["band"] != "live":
            u -= RISK_WEIGHT * est.get((l["lot_id"], int(weekend), hour), 0.0)
        return u

    pool = lots
    if policy == "labels":   # a live lot that shows "Full" is not picked, unless every lot is like that
        pool = [l for l in lots if not (l["band"] == "live" and occ[l["lot_id"]] >= FULL_AT)] or lots
    pick = max(pool, key=utility)
    if arrive[pick["lot_id"]] < FULL_AT:
        outcome, wasted = "parked", 0.0
    elif policy == "labels" and pick["band"] != "live" and any(
            l["band"] == "live" and arrive[l["lot_id"]] < FULL_AT for l in lots):
        outcome, wasted = "backup_hold", d["hold_min"]
    else:
        outcome, wasted = "searched", d["search_min"]
    return {"lot_id": pick["lot_id"], "band": pick["band"], "outcome": outcome, "wasted_min": wasted,
            "repeat_prob": round(REPEAT_BASE * REPEAT_MULT[outcome], 4)}
