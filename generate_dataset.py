"""Synthetic parking data for Park+ (fixed seed, so it reproduces exactly). Not Park+ data.

Shaped to public facts in RESEARCH.md:
- bookable parking is deepest in Delhi NCR, Bengaluru and Mumbai, so the 12 destinations sit in those metros
  (ParkAppsHub review, 2026);
- managed-lot fees are typically Rs 20-100 an hour (same source), so lot prices span that range, in one unit;
- clients include malls and corporate parks (parkplus.io), so destinations are malls, office parks and markets.
Occupancy curves, driver choices and every rate are assumptions in simulate.py.

Writes data/lots.csv, data/lot_hours.csv, data/trips.csv, data/outcomes.csv and app/data.js (what the prototype
filters).
"""
import csv
import json
import random
from datetime import date, timedelta
from pathlib import Path
from statistics import median

import simulate as sim

SEED = 42
ROOT = Path(__file__).parent
DATA = ROOT / "data"
START = date(2026, 10, 8)        # 8 weeks: weeks 1-4 history, weeks 5-8 trips
DAYS = 56
CUTOFF = START + timedelta(days=28)
TRIPS_PER_DAY = {("mall", 0): 12, ("mall", 1): 22, ("office", 0): 14, ("office", 1): 3, ("market", 0): 12, ("market", 1): 15}

# (dest_id, destination, city, type, [(lot name, band, Rs per hour, walk minutes, spaces)]). Swap for another company.
DESTINATIONS = [
    ("D01", "Mall, Gurugram", "Delhi NCR", "mall", [("Mall basement P1", "live", 60, 2, 450), ("Open lot, gate 4", "confirmed", 40, 4, 140), ("Service-lane parking", "listed", 20, 6, 50)]),
    ("D02", "Office park, Gurugram", "Delhi NCR", "office", [("Tower basement", "live", 50, 1, 600), ("Multi-level lot", "confirmed", 30, 5, 220), ("Roadside lot", "listed", 20, 7, 60)]),
    ("D03", "Market, South Delhi", "Delhi NCR", "market", [("Market multi-level", "confirmed", 40, 3, 260), ("Open lot, block A", "listed", 30, 2, 70), ("Roadside parking", "listed", 20, 4, 45)]),
    ("D04", "Mall, Noida", "Delhi NCR", "mall", [("Mall basement", "live", 80, 2, 520), ("Surface lot", "confirmed", 50, 4, 160), ("Open plot opposite", "listed", 30, 7, 80)]),
    ("D05", "Office park, Noida", "Delhi NCR", "office", [("Campus basement", "live", 40, 2, 500), ("Surface lot", "listed", 20, 5, 120), ("Service road", "listed", 20, 8, 60)]),
    ("D06", "Mall, Whitefield", "Bengaluru", "mall", [("Mall basement", "live", 70, 2, 480), ("Open lot", "confirmed", 40, 5, 150), ("Roadside lot", "listed", 20, 7, 55)]),
    ("D07", "Tech park, Outer Ring Road", "Bengaluru", "office", [("Tech park basement", "live", 60, 3, 650), ("Pay-and-park lot", "confirmed", 40, 6, 180), ("Service road", "listed", 20, 9, 70)]),
    ("D08", "Market, Indiranagar", "Bengaluru", "market", [("Multi-level lot", "confirmed", 50, 4, 200), ("Side-street lot", "listed", 30, 3, 50), ("Roadside parking", "listed", 20, 5, 40)]),
    ("D09", "Mall, Lower Parel", "Mumbai", "mall", [("Mall basement", "live", 100, 1, 400), ("Multi-level lot", "confirmed", 60, 4, 250), ("Open plot", "listed", 40, 6, 60)]),
    ("D10", "Office park, BKC", "Mumbai", "office", [("Building basement", "live", 100, 2, 550), ("Pay-and-park lot", "confirmed", 60, 5, 200), ("Roadside lot", "listed", 30, 8, 70)]),
    ("D11", "Market, Bandra", "Mumbai", "market", [("Multi-level lot", "confirmed", 60, 4, 180), ("Lane parking", "listed", 40, 2, 40), ("Roadside parking", "listed", 30, 5, 35)]),
    ("D12", "Station area, Andheri", "Mumbai", "market", [("Pay-and-park lot", "confirmed", 40, 3, 150), ("Open plot", "listed", 20, 5, 80), ("Roadside parking", "listed", 20, 2, 40)]),
]
BANDS = ["live", "confirmed", "listed"]
OUTCOMES = ["parked", "backup_hold", "searched"]


def lots() -> list[dict]:
    out = []
    for dest_id, name, city, kind, rows in DESTINATIONS:
        for n, (lot_name, band, price, walk, cap) in enumerate(rows, 1):
            out.append(dict(lot_id=f"{dest_id}-{'ABC'[n - 1]}", dest_id=dest_id, dest_name=name, city=city,
                            dest_type=kind, lot_name=lot_name, band=band, price_per_hour=price, walk_min=walk,
                            capacity=cap))
    return out


def _write(name: str, rows: list[dict]) -> Path:
    path = DATA / f"{name}.csv"
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    return path


def generate() -> Path:
    rng = random.Random(SEED)
    DATA.mkdir(exist_ok=True)
    L = lots()
    by_dest = {}
    for l in L:
        by_dest.setdefault(l["dest_id"], []).append(l)
    offset = {l["lot_id"]: rng.gauss(0, sim.LOT_SD) for l in L}

    # hourly occupancy snapshots: what a sensor, the entry/exit log or an operator count would show
    snaps, occ = [], {}
    for i in range(DAYS):
        day = START + timedelta(days=i)
        wk = day.weekday() >= 5
        for dest_id, dl in by_dest.items():
            busy = rng.gauss(0, sim.DAY_SD)          # a busy day fills every lot at the destination
            for l in dl:
                for h in sim.HOURS:
                    mean = sim.base_occupancy(l["dest_type"], h, wk) + sim.BAND_OFFSET[l["band"]] + offset[l["lot_id"]] + busy
                    o = round(sim.occupancy(mean, rng), 3)
                    occ[(l["lot_id"], day, h)] = o
                    snaps.append(dict(lot_id=l["lot_id"], day=day.isoformat(), hour=h, is_weekend=int(wk),
                                      occupancy=o, is_full=int(o >= sim.FULL_AT)))
    est = sim.estimate((s["lot_id"], s["is_weekend"], s["hour"], s["is_full"]) for s in snaps if s["day"] < CUTOFF.isoformat())

    # parking trips started from the app in weeks 5-8, each played under both policies
    trips, outcomes, rows = [], [], []
    cities = sorted({l["city"] for l in L})
    for i in range(28, DAYS):
        day = START + timedelta(days=i)
        wk = day.weekday() >= 5
        for dest_id, dl in by_dest.items():
            kind = dl[0]["dest_type"]
            lam = TRIPS_PER_DAY[(kind, int(wk))]
            weights = [sim.base_occupancy(kind, h, wk) ** 2 for h in sim.HOURS]   # people come when it is busy
            for _ in range(max(0, round(rng.gauss(lam, lam ** 0.5)))):
                h = rng.choices(list(sim.HOURS), weights)[0]
                tid = len(trips) + 1
                trips.append(dict(trip_id=tid, trip_date=day.isoformat(), hour=h, is_weekend=int(wk), dest_id=dest_id, city=dl[0]["city"]))
                now = {l["lot_id"]: occ[(l["lot_id"], day, h)] for l in dl}
                d = sim.draws(dl, rng)
                row = [cities.index(dl[0]["city"]), h, int(wk)]
                for policy in ("today", "labels"):
                    r = sim.play(dl, now, est, wk, h, policy, d)
                    outcomes.append(dict(trip_id=tid, policy=policy, **r))
                    row += [BANDS.index(r["band"]), OUTCOMES.index(r["outcome"]), r["wasted_min"]]
                rows.append(row)

    _write("lots", L)
    _write("lot_hours", snaps)
    _write("trips", trips)
    out = _write("outcomes", outcomes)

    # the prototype's example: the three lots at D01 on a weekend, at the times the visitor can pick
    hist_days = sorted({d for (_, d, _) in occ if d < CUTOFF and d.weekday() >= 5})
    example = {"dest": DESTINATIONS[0][1], "weekend_days": len(hist_days), "lots": []}
    for l in by_dest["D01"]:
        hours = {}
        for h in (11, 15, 19):
            os_ = [occ[(l["lot_id"], d, h)] for d in hist_days]
            hours[h] = {"full_days": sum(o >= sim.FULL_AT for o in os_),
                        "free": max(0, round(l["capacity"] * (1 - median(os_))))}
        example["lots"].append({k: l[k] for k in ("lot_id", "lot_name", "band", "price_per_hour", "walk_min", "capacity")} | {"hours": hours})
    # the estimate checked on weeks 5-8, same buckets as estimate_check in sql/queries.sql
    later = sim.estimate((s["lot_id"], s["is_weekend"], s["hour"], s["is_full"]) for s in snaps if s["day"] >= CUTOFF.isoformat())
    band = {l["lot_id"]: l["band"] for l in L}
    check = {}
    for k, p in est.items():
        if band[k[0]] != "live":
            b = "Never full" if p == 0 else "Sometimes full" if p < 0.5 else "Usually full"
            check.setdefault(b, []).append((p, later[k]))
    est_check = [[b, len(v), round(100 * sum(p for p, _ in v) / len(v), 1), round(100 * sum(a for _, a in v) / len(v), 1)]
                 for b, v in check.items()]
    (ROOT / "app" / "data.js").write_text(
        f"const EST_CHECK = {json.dumps(sorted(est_check, key=lambda r: ['Never full', 'Sometimes full', 'Usually full'].index(r[0])))};\n"
        f"const MIN_LOST = {json.dumps({'searched': sum(sim.SEARCH_MIN) / 2, 'backup_hold': sum(sim.HOLD_MIN) / 2})};\n"
        f"const N_TRIPS_ALL = {len(trips)};\n" +
        "// Written by generate_dataset.py (synthetic). ROWS: one parking trip each, weeks 5-8:\n"
        "// [city, hour, weekend, today: band, outcome, wasted min, labels: band, outcome, wasted min]\n"
        f"const CITIES = {json.dumps(cities)};\nconst BANDS = {json.dumps(BANDS)};\nconst OUTCOMES = {json.dumps(OUTCOMES)};\n"
        f"const REPEAT = {json.dumps({k: sim.REPEAT_BASE * v for k, v in sim.REPEAT_MULT.items()})};\n"
        f"const FUEL_INR_PER_MIN = {sim.FUEL_INR_PER_MIN};\nconst N_LOTS = {len(L)};\n"
        f"const EXAMPLE = {json.dumps(example)};\n"
        f"const ROWS = {json.dumps(rows, separators=(',', ':'))};\n")
    return out


if __name__ == "__main__":
    print(f"wrote {generate()}")
