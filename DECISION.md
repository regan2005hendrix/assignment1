# Priya's route review — 3–9 August 2026

## Verdict

**Provisional verdict under the stated REC-114 route proxy: flag R-26 and R-33 as persistently late.** R-26 scores **5.5 minutes** and R-33 **5.0 minutes** against the applicable timetable. The ranked worst three are **(1) R-26, (2) R-33, (3) R-27**. R-27 scores **4.0 minutes** and is **not** flagged late; it wins the third review slot over R-37 on the published tie-break. This ranking is a priority list, not a claim that all three failed the lateness line. Investigate the **R-35 Wednesday incident separately**: 19 valid trip observations sum to 975 late minutes on 5 August, despite a 1-minute persistent weekly score.

These are trip observations, not rider counts or refund amounts. The export contains neither passenger loads nor verified arrival events. Do not multiply by riders or book refunds from this file alone.

The supplied file covers Monday through Sunday, though Priya describes a Friday review. The user chose the full seven-day file as this exercise's reporting week. If the review actually happened before the weekend, the Saturday and Sunday evidence was unavailable then and this retrospective verdict must not be presented as a contemporaneous Friday decision.

**Sensitivity that can change the decision:**

| Departure window | REC-114 interpretation | Worst three | R-14 score and verdict |
|:---|:---|:---|:---|
| 3–9 Aug (chosen) | Revised runtime for all trips on listed routes from 5 Aug (route proxy) | R-26 5.5, R-33 5.0, R-27 4.0 | 3.0 min, clear |
| 3–9 Aug | Revised runtime only for trips provably identified as 4xx (`strict`) | R-14 8.5, R-26 5.5, R-33 5.0 | 8.5 min, late |
| 3–7 Aug (true Friday cutoff) | Route proxy | R-26 5.5, R-33 5.0, R-14 4.0 | 4.0 min, clear |
| 3–7 Aug | Provable 4xx only | R-14 8.5, R-26 5.5, R-33 5.0 | 8.5 min, late |

No supplied field proves which vehicles are 4xx: `vehicle_series` has only the two-digit values `01`–`40` and matches the route-number suffix on all **5,292** rows; `schedule_v2.csv` joins by route, not vehicle. Thus `strict` applies **zero** revisions and the chosen route proxy applies **188** valid trip revisions. Neither interpretation proves the physical vehicle classes. The proxy is a reconciliation assumption, not a verified implementation of the vehicle-specific directive; obtaining the missing mapping could change the official verdict. The Friday rows are a counterfactual for timing, not the chosen result.

## Reproducible rule

1. Use scheduled departures from **2026-08-03 through 2026-08-09**, local time. Convert device-reported arrival to India Standard Time using `tz_offset`; compare its actual runtime with the planned runtime. A route's daily median is the median of its valid trip lateness values. Its weekly score is the median of those seven daily medians, giving each day one vote. Negative values remain negative; do not truncate early arrivals to zero.
2. For routes listed in `schedule_v2.csv`, use `revised_runtime_min` starting on that row's `effective_date` as the available route-level proxy for signed REC-114. R-14 gets 53 minutes and R-27 gets 45 minutes from 5 August. This is a **proxy**, because the export's `vehicle_series` contains only `01`–`40`; it cannot identify a 4xx vehicle. The strict interpretation (no provable 4xx matches) is shown above.
3. Reject unparseable timestamps and actual runtimes below 10 or above 180 minutes. Do not silently fix `08:60` or accept trips arriving before departure. One `+00:00` device stamp is converted to IST rather than discarded.
4. A route is **late at a score of at least 5 minutes**. Rank all routes by descending weekly score, then descending share of valid trips at least 5 minutes late, then route code. The third slot can therefore be a route that is below the flagging threshold. The incident list is separate from the persistent ranking.

The MCP client parsed **5,292 rows**, excluded **24** malformed timestamps and **18** implausible runtimes, and evaluated **5,250** valid trips on **40** routes. Run `python mcp_client.py review_routes` to reproduce. `route_evidence` and `trip_evidence` expose the daily and trip calculations without publishing raw ops chatter or rider details.

## One verdict per route

The score is minutes late against the applicable timetable. “Late trips” counts observations at least 5 minutes late; it is not a rider count.

| Rank | Route | Verdict | Weekly score (min) | Valid trips | ≥5 min trips |
|---:|:---|:---|---:|---:|---:|
| 1 | R-26 | late | 5.5 | 103 | 51 |
| 2 | R-33 | late | 5.0 | 104 | 64 |
| 3 | R-27 | not late | 4.0 | 143 | 70 |
| 4 | R-37 | not late | 4.0 | 105 | 50 |
| 5 | R-31 | not late | 3.5 | 112 | 44 |
| 6 | R-14 | not late | 3.0 | 118 | 55 |
| 7 | R-17 | not late | 3.0 | 147 | 50 |
| 8 | R-40 | not late | 3.0 | 152 | 49 |
| 9 | R-08 | not late | 3.0 | 126 | 37 |
| 10 | R-07 | not late | 3.0 | 147 | 43 |
| 11 | R-15 | not late | 3.0 | 119 | 34 |
| 12 | R-34 | not late | 2.5 | 124 | 37 |
| 13 | R-05 | not late | 2.0 | 105 | 33 |
| 14 | R-19 | not late | 2.0 | 125 | 36 |
| 15 | R-18 | not late | 2.0 | 154 | 44 |
| 16 | R-09 | not late | 2.0 | 146 | 41 |
| 17 | R-21 | not late | 2.0 | 124 | 34 |
| 18 | R-02 | not late | 2.0 | 105 | 27 |
| 19 | R-39 | not late | 2.0 | 154 | 38 |
| 20 | R-11 | not late | 2.0 | 137 | 32 |
| 21 | R-22 | not late | 2.0 | 112 | 26 |
| 22 | R-12 | not late | 1.5 | 112 | 22 |
| 23 | R-35 | not late | 1.0 | 132 | 35 |
| 24 | R-03 | not late | 1.0 | 103 | 27 |
| 25 | R-20 | not late | 1.0 | 145 | 36 |
| 26 | R-38 | not late | 1.0 | 146 | 36 |
| 27 | R-25 | not late | 1.0 | 139 | 32 |
| 28 | R-32 | not late | 1.0 | 133 | 29 |
| 29 | R-10 | not late | 1.0 | 126 | 23 |
| 30 | R-01 | not late | 1.0 | 153 | 26 |
| 31 | R-24 | not late | 1.0 | 146 | 22 |
| 32 | R-36 | not late | 1.0 | 132 | 18 |
| 33 | R-28 | not late | 0.5 | 151 | 22 |
| 34 | R-04 | not late | 0.0 | 144 | 21 |
| 35 | R-23 | not late | 0.0 | 132 | 15 |
| 36 | R-30 | not late | 0.0 | 147 | 16 |
| 37 | R-16 | not late | 0.0 | 146 | 14 |
| 38 | R-13 | not late | -1.0 | 133 | 14 |
| 39 | R-29 | not late | -1.0 | 151 | 11 |
| 40 | R-06 | not late | -1.5 | 117 | 7 |

Trip ID links open the bundled CSV at the cited line; use the MCP `trip_evidence` tool for the computed record.

## Calls I would defend in the review

### 1. Apply REC-114 by route, while naming the missing vehicle key

**Rule.** From 5 August, use the revised runtime for the two route codes listed in `schedule_v2.csv`; use the export runtime before then. A fresh file with an explicit 4xx vehicle identity should instead apply the revision only to those trips. This implements the signed reconciliation instruction using the only join key in the supplied files.

**Case it breaks on.** [T1-01701](data/trips.csv#L1702), R-14 on 5 August, is 8 minutes late against its 45-minute export runtime but on time against the 53-minute revision. We cannot prove that vehicle `14` was 4xx. The route proxy could clear a genuinely late non-4xx trip. I keep it because ignoring a signed revised timetable would make the review irreconcilable with ops' current numbers. The 85 valid R-14 trips from 5–9 August have **674 aggregate late minutes** against export runtimes and **14** against the revision, a **660-minute** calculation swing.

**Cost and payer.** Under the literal no-match interpretation, R-14's score is **8.5 minutes**, rank **1**, and late. Under the chosen proxy it is **3.0 minutes**, rank **6**, and clear. If these buses were not 4xx, the rider refund and trust side bears the risk of an incorrect clear; if they were, an export-based flag would unfairly hit the R-14 depot head's incentive. R-27's revised benchmark also affects the third review slot.

**What changes the call.** A vehicle master or trip-level series code identifying which records are 4xx, or a REC-114 owner confirming route-wide application. Recompute both routes immediately with that key. Until then, retain the explicit `strict` sensitivity result in the tool.

### 2. Rank recurring delay, and open a separate R-35 incident

**Rule.** Use the median of each route's daily medians for the weekly ranking; never delete a genuine bad day from the evidence. A one-day surge gets an incident review even if it does not establish persistent lateness.

**Case it breaks on.** R-35's [T1-04505](data/trips.csv#L4506) is part of a day when all **19** valid R-35 trips were heavily late: Wednesday's median is **52 minutes**, versus **0–2 minutes** on the other six days. The route's weekly score is only **1 minute**, so the rule clears R-35 despite a serious rider-facing day. The ops note says the western corridor diverted for roughly 35 minutes in the Wednesday morning, but it does not identify R-35 and the spike extends into the evening. I will not assign that note to R-35 as a proven explanation.

**Cost and payer.** Those 19 Wednesday observations sum to **975 late minutes**; affected riders and the refund queue could pay for a quiet weekly label. A simple trip mean, **8.05 minutes**, would instead put R-35 at the top and risk costing its depot head an on-time incentive for six normal days. Keep the incident visible and ask for rider or dispatch corroboration before refund decisions.

**What changes the call.** Similar surges on additional days, reliable rider arrival records showing persistent delay, or an ops policy that explicitly ranks total bad trip exposure rather than repeatability. The incident still merits investigation on its own.

### 3. Put the threshold on the line: R-33 is late at exactly five

**Rule.** A weekly score **≥5** minutes is late. The same inclusive boundary counts late trip observations in the tie-break; this is fixed before looking at a depot's incentive.

**Case it breaks on.** R-33 scores **exactly 5.0** minutes. Its daily medians are **4, 5, 5, 7, 5, 8, 5**; a strict `>5` rule would clear it, even though **64 of 104** valid trips are at least five minutes late. R-33 is therefore the boundary case where the chosen rule penalizes a depot on a narrow line. I keep the inclusive boundary because a five-minute rider wait should count as five, and changing the operator for this one route after seeing the result would be indefensible.

**Cost and payer.** The R-33 depot head bears an incentive review from this call; the alternative sends 64 observed late trips to the unflagged side of Priya's report. The data cannot price the incentive or refunds.

**What changes the call.** A signed service-level tolerance that defines five minutes as still on time, or verified timing uncertainty around the route median large enough to move its score below five.

### 4. Keep R-27 third, but do not label it late

**Rule.** Rank all 40 routes by score; when scores tie, use the proportion of valid trips at least five minutes late, then route code. Label lateness separately using the five-minute score line.

**Case it breaks on.** R-27 and R-37 both score **4.0** minutes. R-27's **70/143 = 49.0%** late observations narrowly beat R-37's **50/105 = 47.6%**. [T1-03432](data/trips.csv#L3433) is exactly five minutes late only under R-27's revised 45-minute runtime; its export runtime of 50 minutes would call it on time. The tie-break is sensitive to REC-114 and two disputed R-27 boundary trips could reverse the order. I still publish one order so the third drilldown slot is actionable.

**Cost and payer.** R-27 gets the third review slot while R-37 waits, although neither depot is formally flagged late. R-27's **70** late trip observations should reach the rider-support investigation queue; R-37 has **50**. These are different trip volumes and do not measure people. Treating third place as a failed KPI would unfairly charge R-27's depot head; the memo explicitly forbids that reading.

**What changes the call.** Proof that at least two of R-27's five-minute observations such as T1-03432 and [T1-03532](data/trips.csv#L3533) should use the export schedule, or a verified passenger-load denominator for ranking rider exposure. Either could put R-37 third.

### 5. Reject impossible records, adjust the UTC stamp

**Rule.** Parse timestamps exactly; convert offset-stamped arrivals to IST; reject malformed arrivals and travel durations outside 10–180 minutes. Keep an exclusion count and trip-level reason.

**Case it breaks on.** [T1-01691](data/trips.csv#L1692) appears to complete a R-14 trip in **−5 minutes** and is removed; it could instead be a badly stamped real delay, so exclusion loses potential rider evidence. [T1-02864](data/trips.csv#L2865) says `+00:00`; conversion gives a **48-minute** runtime and **−2 minutes** lateness, while naive wall-clock subtraction says **−332 minutes**. A mislabeled offset would make that adjustment wrong. I keep both deterministic checks because impossible travel and a coherent UTC stamp are stronger evidence than the raw wall clocks alone.

**Cost and payer.** **42/5,292 rows (0.79%)** are excluded. Affected riders could be missed if bad device records conceal real lateness; depot heads could be penalized if impossible records are accepted as truth. The one adjusted UTC trip is retained.

**What changes the call.** Independent GPS pings, dispatch timestamps, or device configuration that reconstruct the 42 records or disproves the UTC offset. Re-run the same rule on corrected input.

### 6. Use the full supplied week, with a visible chronology caveat

**Rule.** This exercise's reporting window is all supplied departures from 3–9 August, as the user chose. The server's `as_of` parameter permits a true Friday cutoff without editing code.

**Case it breaks on.** A real Friday 7 August review cannot know the 8–9 August trips. On Friday-only data, the top three would be **R-26 (5.5), R-33 (5.0), R-14 (4.0)**; on the full week R-27 takes third at **4.0** and R-14 falls to **3.0**. The seven-day choice makes a retrospective weekly report useful but cannot be represented as a prediction made on Friday.

**Cost and payer.** **1,494 valid Saturday–Sunday trips** affect the retrospective evidence, and the third depot reviewed changes. A prematurely shared full-week result could mislead Priya and charge the wrong depot head. The report title and cutoff therefore carry the dates explicitly.

**What changes the call.** Confirmation that the review must be an as-of-Friday artifact. Then rerun `review_routes` with `{"as_of":"2026-08-07"}` and publish that ranking instead.

## Next evidence to request

The decisive missing item is a vehicle-to-series mapping for REC-114. Then ask dispatch for independent R-35 Wednesday arrivals and rider/support counts, followed by a signed grace-period definition. Those three inputs could change both the top-three and the financial consequences; more model prose would not.
