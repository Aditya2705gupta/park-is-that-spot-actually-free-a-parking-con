# Fewer wasted trips to full lots: a parking confidence label for Park+

An independent project on **Park+**, built with public information by Aditya Gupta, B.Tech, NSUT.
It is not affiliated with or endorsed by Park+.

**Live prototype:** https://park-is-that-spot-actually-free-a-p.vercel.app  ·  **Report:** [report/report.pdf](report/report.pdf)

> Synthetic data, generated to match public facts. Findings are illustrative, not the company's real numbers.

## Problem

Park+ lot cards show price and distance, but never whether a spot is free or how old the information is. Most lot
pages say "Booking is not available at this site. You can park here as per availability", so a driver finds out a
lot is full only after driving there.

- A 2026 review synthesis lists "parking spot availability and pricing information is not always accurate or
  current" among the app's common complaints ([ParkAppsHub, 2026](https://parkappshub.com/apps/park-plus/)).
- Parking is Park+'s founding wedge ([Z47 founder podcast, Sep 2026](https://www.z47.com/z47-moments/village-to-building-profitable-business-in-3-months-amit-lakhotia-park)),
  the site claims 1 million+ parking locations, and business clients include DLF, TCS and Select Citywalk
  ([parkplus.io](https://www.parkplus.io/)). Bookable parking is deepest in Delhi NCR, Bengaluru and Mumbai, at
  Rs 20-100 an hour at managed lots ([ParkAppsHub, 2026](https://parkappshub.com/apps/park-plus/)).
- My walk through the Android app (26 Dec 2026, [research/teardown.md](research/teardown.md)) found no free-spot
  count, update time or confidence on any card, a "Book now" button that opens "Booking is not available", and a lot
  photo that is a desktop screenshot dated 07-12-2021.

## The customer

A driver heading to a mall or office park on a weekend evening, choosing between a cheap lot that may be full and a
dearer one that probably isn't.

1. Finds Parking under All Services, "Trips and travel": 1 tap and 2 swipes from home, about 15 seconds.
2. Searches the destination: map pins show distance only; the list shows prices in four different units.
3. Opens the cheap lot: "Booking is not available at this site. You can park here as per availability."
4. Drives there. If it is full, circles for another lot. The app has no fallback for today's trip, and help is a
   bot menu with agents offline.

Where it hurts: step 3 gives no way to judge the risk, and step 4 is where the minutes the app promised to save are
lost. Two real reviews show the split. Where Park+ owns the gate, a society RFID activation is called "flawless"
(Google Play via [AppBrain](https://www.appbrain.com/app/park-%7C-fastag-car-insurance/com.ovunque.parkwheels), 12 Dec 2026).
Where it only lists a lot, availability is "not always accurate or current" ([ParkAppsHub, 2026](https://parkappshub.com/apps/park-plus/)),
and when something goes wrong, support "keeps redirecting me to predefined options without allowing me to connect
with a human representative" (Google Play via [AppBrain](https://www.appbrain.com/app/park-%7C-fastag-e-challan/com.ovunque.parkwheels), 14 Dec 2026).

## Findings

From a simulation of 4,374 synthetic parking trips to 36 lots at 12 destinations, each trip played under both
versions (`simulate.py`, `sql/queries.sql`):

1. **162.1 trips per 1,000 end at a full lot today; with labels, 78.2 do** (wasted trips: full on arrival with no
   backup). Full on arrival of any kind falls to 119.8, and 41.6 of those are caught by the backup hold.
2. **Listed lots cause the most waste:** 62.2% of today's trips go to listed lots and 20.8% of those arrive to a
   full lot, against 9.8% at recently confirmed lots and 6.3% at live lots.
3. **Minutes lost fall from 2,826 to 1,564 per 1,000 trips**, about ₹7,064 to ₹3,909 of fuel at Rs 2.5 a minute
   (my assumption).
4. **The 30-day repeat parking rate rises from 46.8% to 48.3%**, because fewer drivers have a bad trip (the repeat
   rates per outcome are assumptions).
5. **Trade-off:** listed lots' share of trips falls from 62.2% to 52.5%; live lots rise from 12.7% to 17.9%.
6. **The "often full" estimate holds up on later weeks:** lot-hours it called "usually full" (predicted 69.4%)
   were full 62.9% of the time in weeks 5 to 8; "never full" ones were full 0.5% of the time.
7. **Waste clusters where there is no live lot or a tight office lot:** 4.98 minutes lost per trip at the worst
   destination (a tech park) against 0.97 at the best (a mall with a live basement).

## Recommendations

1. **Add the confidence line to every lot card and the booking screen** (Live, Recently confirmed, Listed, with
   "full on k of the last 8 weekend days at this hour" for non-live lots). Owner: parking marketplace PM. Expected
   impact in the simulation: wasted trips 162 → 78 per 1,000. Test: A/B by driver, below.
2. **Offer a free 15-minute backup hold at a live lot** whenever the chosen lot is not live. Owner: parking PM with
   B2B access-control (live lots are the gate-connected ones). Cap holds per lot. Test: inside the same A/B, log
   holds used and holds turned away.
3. **Add "Report full on arrival"**, which downgrades a lot's label for the next few hours. Owner: parking PM. Test:
   shadow mode first, comparing reports with the lot's own counts where it has them.
4. **Give partner success a per-lot freshness score** so they can sell the upgrade from Listed to Live to mall and
   office clients. Owner: partner success.

## Product thinking

- **Why this first:** Park+ can't put sensors in every lot at once, but it can stop presenting stale data as live
  truth. Honesty about freshness is cheaper than hardware, and it protects the gate-connected lots that are live.
- **Success metric:** wasted trips (full on arrival with no backup) per 1,000 parking trips, by label band. In the
  product this is measured by "full on arrival" reports and returns to search within 20 minutes.
- **Guardrail:** parking trips started per search. Labels must not scare drivers away from the app.
- **Smallest version worth shipping:** the label line and the "full on k of the last 8" count from hourly counts
  that Park+ already has for gate-connected lots and entry logs. The backup hold and the report button come in the
  same release; ML prediction does not.
- **Trade-off:** marking lots as merely Listed cuts their trips (62.2% → 52.5% share in the simulation). I accept
  that, because sending drivers to full lots costs more in churn, and the label gives listed partners a reason to
  connect.
- **A/B plan:** variant = labels and backup hold, control = today's cards; 50/50 by driver in Delhi NCR, Bengaluru
  and Mumbai; 4 weeks (four weekend evening peaks), then 30 days of repeat tracking. Ship if wasted trips fall by at
  least a third and trips started per search fall by less than 5%.
- **What to test next:** whether "Recently confirmed" needs a time cut-off (for example 2 hours) before it drops
  to Listed, and whether price-confirmed dates change which lot drivers pick.

## Business questions

- How many parking trips end at a full lot, and at which kind of lot?
- If each card says how fresh its availability is, how many of those trips are avoided?
- How many minutes and rupees of fuel does that save per 1,000 trips?
- What does it cost listed lots in trips?
- Is a simple "how often full at this hour" count accurate enough to show drivers?

## SQL queries

| Query | Purpose | Rows |
|---|---|---|
| `full_rate_by_band_today` | Today's trips and full-on-arrival rate by label band | 3 |
| `policy_compare` | Today against labels: full on arrival, wasted trips, holds, minutes, fuel, repeat rate per 1,000 trips | 2 |
| `compare_by_band_today` | The same comparison, grouped by the lot type the driver would pick today | 3 |
| `trip_shift` | Share of trips by band under each version (the trade-off) | 6 |
| `estimate_check` | The "often full" estimate from weeks 1-4 against what happened in weeks 5-8 | 3 |
| `worst_destinations_today` | Destinations ranked by minutes lost per trip today (RANK) | 12 |

## Walkthrough

1. Open the prototype. The customer view shows a Park+-style list of three lots near "Mall, Gurugram" (synthetic)
   on a Saturday at 7 pm, with confidence labels on.
2. Tap "Directions" on the cheapest lot, Service-lane parking. Its card says "Not live: last confirmed 3 days ago"
   and "Full on 6 of the last 8 weekend days at 7 pm".
3. Leave "Hold a backup spot" on and tap "Start drive". The lot is full; tap "Go to my backup spot" and you park
   at the live basement. The log shows 4.5 minutes lost. Tap "Report full on arrival" to downgrade the label.
4. Switch to "Today's app" and repeat: the card shows only price and distance, the lot is full, and "Find another
   lot" costs 17.5 minutes.
5. Try 11 am: every lot has space, and the labels say so.
6. Flip to the Park+ team view. Filter by metro, lot picked today, time and day; the table and chart recompute from
   the 4,374 sample trips. "Check the numbers" links each figure to its SQL lines and CSV files.

## Tested with

The three scenarios from PLAN.md, each a pytest in `tests/test_simulate.py`, all passing:

1. **Every lot is live:** no backup holds are used, and full-on-arrival with labels is under half of today's
   (only lots that fill during the drive remain).
2. **No lot ever fills:** zero wasted trips and zero minutes lost under both versions, and drivers pick the same
   lots (labels change nothing).
3. **A destination with no live lot:** no backup hold is ever possible, but labels still cut searches by steering
   drivers away from lots that are usually full.

Also tested: the estimate is the plain share of full snapshots, and the SQL `policy_compare` result matches the
Python figures from `data/outcomes.csv`.

## How I used AI

Claude wrote the data generator, the simulation, the SQL, the prototype and the first drafts of this README and the
deck, from my teardown and Muse's research. I checked by hand that the prototype's headline (78 against 162) and
the team-view table match `policy_compare` on Neon, that each customer-view label matches the counts in
`lot_hours.csv`, and that every company fact has a source in RESEARCH.md. One correction: the first estimate check
weighted weekday hours more than weekend hours in SQL but not in Python, so the two disagreed (62.4% against
62.9%); I made both average lot-hours equally.

## Decisions

- **Product track, phone teardown:** evidence is my own walk through the app plus review quotes in RESEARCH.md.
- **Synthetic data, designed lots:** Park+ publishes no occupancy data. The 36 lots are a hand-written table in
  `generate_dataset.py` (so another company's lots can be swapped in); occupancy and trips are random with seed 42.
- **"Model" = a frequency count**, not ML: the share of the last 4 weeks' hourly counts that were full, by lot,
  weekday or weekend, and hour. A driver can understand "full on 6 of the last 8", and an analyst can audit it.
- **Backup hold for both non-live bands** (Recently confirmed and Listed), only when the destination has a live lot
  with space.
- **The phone shows the most likely outcome** (full if the lot was full on at least half of the last 8 weekend
  days at that hour), so the demo is repeatable. The team view uses the full random simulation.
- **One price unit (₹ per hour)** on every card, since the teardown found four.
- **Inter** for the page and the phone: I couldn't read Park+'s site CSS offline, and Inter is the nearest free
  match to the type in the app screens. Accent is the app's button purple.
- **Fuel at Rs 2.5 a minute** of stop-start driving, stated as an assumption.

## Limitations

- Synthetic data: real occupancy, choice behaviour and repeat rates will differ. The rates are mine, not Park+'s.
- The simulation trusts live feeds except for drift during the drive; real sensors fail and lag more.
- Price changes on arrival (the other half of the review complaint) are shown on the card but not simulated.
- Drivers are assumed to read and weigh the label; the A/B test is what proves or kills that.
- The teardown is one session on one Android phone without location shared, so distances on the first screens came
  from a fallback position.

## Reproduce

Needs a Postgres connection string in `.env` as `DATABASE_URL` (a free Neon database works).

```bash
pip install -r requirements.txt
python generate_dataset.py      # writes data/*.csv and app/data.js (fixed seed)
python helpers.py               # loads the CSVs into Postgres and runs every query in sql/queries.sql
python -m pytest -q
```
