# Corridor experiment report

3 km left-hand synthetic corridor; 20 training runs (5 designs × 2 demand scenarios × 2 seeds).
The day and night traffic volumes are assumptions. No external crash data trained the conflict proxy.
SUMO SSM crossing geometry warnings mean conflict counts are incomplete; all comparisons are exploratory.

## Measured averages

| Scenario | Design | Simulated collisions | Higher potential conflicts | Burden / 1,000 vehicle seconds | Passenger s | Freight s | Completion |
|---|---|---:|---:|---:|---:|---:|---:|
| day | combined | 0.00 | 0.00 | 0.554 | 214.3 | 216.7 | 100.0% |
| day | existing_damage | 4.00 | 0.00 | 0.439 | 246.7 | 236.4 | 100.0% |
| day | resurfaced | 4.50 | 0.50 | 0.633 | 213.8 | 208.0 | 100.0% |
| day | targeted_speed_signal | 11.00 | 0.00 | 1.115 | 212.4 | 216.6 | 100.0% |
| day | widened | 0.00 | 0.00 | 0.297 | 201.7 | 203.5 | 100.0% |
| night_freight | combined | 0.00 | 0.00 | 0.687 | 210.8 | 216.2 | 100.0% |
| night_freight | existing_damage | 5.00 | 0.00 | 0.616 | 249.4 | 257.3 | 100.0% |
| night_freight | resurfaced | 4.00 | 1.00 | 0.696 | 211.9 | 217.3 | 100.0% |
| night_freight | targeted_speed_signal | 11.50 | 1.00 | 1.359 | 213.3 | 220.1 | 100.0% |
| night_freight | widened | 0.00 | 0.00 | 0.283 | 200.8 | 202.2 | 100.0% |

## Fresh-seed checks

- day: widened — simulation_candidate_passed.
- night_freight: widened — simulation_candidate_passed.

Resurfacing improved travel time but increased the measured conflict burden in both scenarios; this does not justify retaining damaged pavement. Widening requires 3.2 m additional assumed width and an unverified high cost tier. Do not treat any candidate as construction-ready.