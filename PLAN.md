# Plan: a parking confidence label before the driver leaves

## Who uses it at Park+
- **Customer:** a driver heading to a mall, office park or market in Delhi NCR, Bengaluru or Mumbai, choosing
  between a cheap lot that may be full and a dearer lot that probably isn't. Today the lot card shows price and
  distance only (teardown `09`, `10`, `18`) and most detail pages say "Booking is not available at this site. You
  can park here as per availability" (`11`, `20`).
- **Inside:** the parking marketplace PM who owns lot onboarding and data quality, with partner success (mall and
  office clients see the complaints) and growth (repeat parking trips).

## The one question
If each lot card says how fresh its availability is (Live, Recently confirmed, Listed) and non-live lots offer a
free 15-minute backup hold at a nearby live lot, how many "full on arrival" trips per 1,000 parking trips does that
avoid, and what does it cost in traffic taken away from listed lots?

## Data model (synthetic, fixed seed, labelled synthetic)
- `data/lots.csv`: 36 lots at 12 destinations in Delhi NCR, Bengaluru and Mumbai (the metros where bookable
  inventory is deepest, RESEARCH.md). lot_id, dest_id, dest_name, city, dest_type (mall, office, market), lot_name,
  band (live, confirmed, listed), price_per_hour (Rs 20-100, RESEARCH.md), walk_min, capacity. Designed by hand, so
  a competitor's lots can be swapped in.
- `data/lot_hours.csv`: hourly occupancy snapshot per lot, 8 Oct to 2 Dec 2026 (8 weeks), 8 am to 10 pm.
  lot_id, day, hour, is_weekend, occupancy, is_full. Weeks 1-4 are "history" (what the estimate learns from);
  weeks 5-8 are where trips are simulated and the estimate is checked.
- `data/trips.csv`: one row per parking trip started from the app in weeks 5-8. trip_id, trip_date, hour,
  is_weekend, dest_id, city.
- `data/outcomes.csv`: one row per trip per policy (`today`, `labels`). lot_id, band, outcome (parked,
  backup_hold, searched), wasted_min, repeat_prob.
- Rates (occupancy curves, how drivers weigh price against risk, minutes lost circling, repeat rates) are my
  assumptions, written as constants in `simulate.py`.

## Analysis
- **Python (`simulate.py`):** the fullness estimate (share of the last 4 weeks' snapshots that were full, by lot,
  weekday/weekend and hour) and the two policies.
  - *Today:* the driver picks a lot on price and walk only, drives, and finds it full or not.
  - *Labels:* live lots show the real state (full lots are skipped), non-live lots show the estimate ("Full on 6
    of the last 8 weekend days at 7 pm") and the driver weighs it. If a non-live lot is full on arrival and a live
    lot at the same destination has space, the backup hold sends them there.
- **SQL (`sql/queries.sql`):** trips and full rate by band; the policy comparison (full on arrival, wasted trips,
  wasted minutes and fuel rupees per 1,000 trips, repeat rate); the comparison by band; where trips moved
  (the trade-off); the estimate checked against weeks 5-8; full rate by hour (when the label matters).
- **AI variant, kept simple:** the "model" is a historical full rate per lot and hour, checked on held-out weeks.
  No ML: a frequency table is enough for a first version and anyone can audit it.

## Prototype screen
One page. Customer view: a Park+-style phone with three lots near "Mall, Gurugram" (synthetic) on a weekend.
Controls beside it: "Today's app / With confidence labels" and an arrival time (11 am, 3 pm, 7 pm) that reloads the
cards from the estimate. Today: price and distance only; the cheap lot is full on arrival at 7 pm. Fix: each card
has its label line; the cheap listed lot offers the backup hold; on arrival the hold takes the driver to the live
lot, and a one-tap "Report full" downgrades the label. Team view: filters (city, band chosen today, time of day)
that recompute the comparison from the sample trips, a chart of full-on-arrival by band, and "Check the numbers".

## Three test scenarios (different from the main data)
1. **Every lot is live:** with labels, full-on-arrival falls to the few lots that fill during the drive, and no
   backup holds are used (there is no non-live lot).
2. **No lot ever fills:** both policies have zero wasted trips; labels change nothing.
3. **A destination with no live lot:** the backup hold is never possible, so its full-on-arrival trips all become
   searches; the labels still cut them by steering drivers away from lots that are usually full.
Each is a pytest in `tests/test_simulate.py`.

## Headline number
Wasted trips (full on arrival with no backup) per 1,000 parking trips, today against the labels, filled in from the
run in README.
