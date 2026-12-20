# RoadShield AI demo script — target 1 minute 55 seconds

**0:00–0:20 — The problem, show the overview.** “On a mixed-traffic Indian road, a count of crashes does not tell us how severe the next interaction could be. A damaged surface may slow drivers but also harm comfort and access. Resurfacing can change both travel time and conflict exposure. RoadShield tests those trade-offs.”

**0:20–0:38 — Digital Twin page.** “This is our actual 3 km SUMO corridor: left-hand traffic, a village connection and a freight approach. The map uses local synthetic coordinates. We simulate motorcycles, cars, trucks, buses, auto-rickshaws and light commercial vehicles.”

**0:38–0:55 — Scenario Builder.** “Here I can choose the existing damaged road, resurfacing, widening, targeted speed and signal changes, or a combined design. Day and night freight demand are explicit assumptions. I’ll run a new seed; SUMO writes its result to the isolated USB workspace.”

**0:55–1:15 — Safety Intelligence.** “SUMO’s SSM device records TTC, PET and required deceleration where supported. We deduplicate reciprocal encounters and calculate an inspectable urgency-times-consequence proxy. These are simulated conflicts, never fatality probabilities. The SSM reported junction geometry warnings, so crossing coverage is incomplete.”

**1:15–1:35 — Freight and Optimizer.** “In 20 controlled corridor runs, resurfacing shortened the day passenger trip from 246.7 to 213.8 seconds, while weighted conflict burden rose from 0.44 to 0.63 per 1,000 vehicle-seconds. Widening reduced that measured proxy to 0.30 and passenger time to 201.7 seconds, but needs an assumed extra 3.2 metres of width.”

**1:35–1:55 — Fresh-seed result and limits.** “The widening candidate passed two fresh simulation seeds in both scenarios, with all trips completed. It remains conditional: we lack surveyed right-of-way, actual freight counts, verified Indian highway geometry, and field conflict validation. This is a transparent planning prototype for a future road safety pilot.”

Keep the dashboard visible for most of the recording. If a live run is slow, use the already completed result table and say it was previously executed; do not imply a recording of a run that is not shown.

