-- Every query starts with "-- name: <query_name>". helpers.py runs them by name.
-- Postgres (Neon). helpers.py sets the search_path to this project's schema, so use bare table names.
-- Synthetic data. policy 'today' = price and distance only; 'labels' = confidence label plus backup hold.

-- name: full_rate_by_band_today
SELECT l.band,
       COUNT(*) AS trips,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS share_of_trips_pct,
       ROUND(100.0 * AVG((o.outcome <> 'parked')::int), 1) AS full_on_arrival_pct
FROM outcomes o JOIN lots l USING (lot_id)
WHERE o.policy = 'today'
GROUP BY l.band
ORDER BY full_on_arrival_pct DESC;

-- name: policy_compare
SELECT policy,
       COUNT(*) AS trips,
       ROUND(1000.0 * AVG((outcome <> 'parked')::int), 1) AS full_on_arrival_per_1k,
       ROUND(1000.0 * AVG((outcome = 'searched')::int), 1) AS wasted_trips_per_1k,
       ROUND(1000.0 * AVG((outcome = 'backup_hold')::int), 1) AS backup_holds_per_1k,
       ROUND(1000.0 * AVG(wasted_min)::numeric) AS minutes_lost_per_1k,
       ROUND(1000.0 * AVG(wasted_min)::numeric * 2.5) AS fuel_inr_per_1k,          -- Rs 2.5 a minute, simulate.FUEL_INR_PER_MIN
       ROUND(100.0 * AVG(repeat_prob)::numeric, 1) AS repeat_30d_pct
FROM outcomes
GROUP BY policy
ORDER BY policy DESC;

-- name: compare_by_band_today
-- The same trips, grouped by the kind of lot the driver would pick today.
WITH paired AS (
  SELECT t.trip_id, t.band AS band_today, t.outcome AS today, f.outcome AS labels, t.wasted_min AS min_today, f.wasted_min AS min_labels
  FROM outcomes t JOIN outcomes f ON f.trip_id = t.trip_id AND f.policy = 'labels'
  WHERE t.policy = 'today'
)
SELECT band_today,
       COUNT(*) AS trips,
       ROUND(1000.0 * AVG((today = 'searched')::int), 1) AS wasted_per_1k_today,
       ROUND(1000.0 * AVG((labels = 'searched')::int), 1) AS wasted_per_1k_labels,
       ROUND(AVG(min_today)::numeric, 2) AS minutes_lost_today,
       ROUND(AVG(min_labels)::numeric, 2) AS minutes_lost_labels
FROM paired
GROUP BY band_today
ORDER BY wasted_per_1k_today DESC;

-- name: trip_shift
-- The trade-off: where trips go once lots are labelled.
SELECT o.policy, l.band,
       COUNT(*) AS trips,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (PARTITION BY o.policy), 1) AS share_pct
FROM outcomes o JOIN lots l USING (lot_id)
GROUP BY o.policy, l.band
ORDER BY o.policy DESC, l.band;

-- name: estimate_check
-- The fullness estimate (weeks 1-4) checked against what happened in weeks 5-8, cell by cell.
WITH est AS (
  SELECT lot_id, is_weekend, hour, AVG(is_full) AS predicted
  FROM lot_hours WHERE day < '2026-11-05'
  GROUP BY lot_id, is_weekend, hour
), actual AS (
  SELECT lot_id, is_weekend, hour, AVG(is_full) AS actual
  FROM lot_hours WHERE day >= '2026-11-05'
  GROUP BY lot_id, is_weekend, hour
)
SELECT CASE WHEN e.predicted = 0 THEN '1. never full'
            WHEN e.predicted < 0.5 THEN '2. sometimes full'
            ELSE '3. usually full' END AS label_shown,
       COUNT(*) AS lot_hours,
       ROUND(100.0 * AVG(e.predicted), 1) AS predicted_full_pct,
       ROUND(100.0 * AVG(a.actual), 1) AS actual_full_pct
FROM est e JOIN actual a USING (lot_id, is_weekend, hour)
JOIN lots l USING (lot_id)
WHERE l.band <> 'live'
GROUP BY 1
ORDER BY 1;

-- name: worst_destinations_today
-- Where wasted trips cluster today, ranked by minutes lost per trip.
WITH d AS (
  SELECT t.dest_id, MIN(l.dest_name) AS destination, MIN(t.city) AS city, COUNT(*) AS trips,
         AVG(o.wasted_min)::numeric AS min_per_trip
  FROM outcomes o
  JOIN trips t USING (trip_id)
  JOIN lots l ON l.lot_id = o.lot_id
  WHERE o.policy = 'today'
  GROUP BY t.dest_id
)
SELECT RANK() OVER (ORDER BY min_per_trip DESC) AS rank, destination, city, trips,
       ROUND(min_per_trip, 2) AS minutes_lost_per_trip,
       EXISTS (SELECT 1 FROM lots x WHERE x.dest_id = d.dest_id AND x.band = 'live') AS has_live_lot
FROM d
ORDER BY rank;
