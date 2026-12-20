# Implemented parameter and feature status

| Area | Implemented and measured | Configurable assumption or partial | Future or unavailable |
|---|---|---|---|
| Road geometry | 3 km synthetic left-hand network, main/branch connections, lane count, 3.2 m lane width, approach speed, signal | Damaged surface represented by speed cap, extra width 3.2 m assumed; OSM local-road extract separate | Surveyed highway, curvature, shoulders, gradients, buildings, median, real right-of-way |
| Traffic | Six SUMO vehicle classes; requested/departed/completed, exposure, travel time, queue, hard brake | Day/night arrival gaps, 10/35% truck shares, vehicle lengths/accelerations | Hourly classified counts, OD, observed night freight, pedestrians/cyclists |
| Behaviour | Chennai empirical speeds, acceleration and lateral statistics; IDM fit tested and failed | SUMO IDM parameters and lane changing; standard lanes for main comparison | Validated weak lane discipline, familiarity, stress, overtaking decisions |
| Conflicts | Deduplicated SUMO SSM TTC/PET/DRAC where available; following and some crossing; exposure rates | Urgency/consequence thresholds and class factors | Complete crossing, opposing, pedestrian, close-passing and roadside conflicts; SSM junction warnings |
| Injury severity | Conditional Indian and UK research classifiers with held-out evaluation | Physics-inspired conflict consequence heuristic | Crash occurrence/fatality probability, nationwide India validation |
| Freight/passenger | Vehicle-specific travel times and queues in synthetic demand | 35% night truck share, relative cost tiers | Kerala freight file blocked, local OD/counts, emergency access |
| Optimization | Five executed designs, constrained enumeration, 12 fresh-seed runs | Cost tier and 3.2 m assumed available width | Surveyed costs/land, Bayesian optimization, NSGA-II, construction plans |
| ML | GP/RF/XGBoost simulation regressors, Indian LR/RF/XGB, UK LR, native TreeSHAP | Tiny corridor design space; no real-world validation | Trained freight LightGBM, CV, GNN, causal effect estimates |
| Interface | FastAPI, static dashboard, Streamlit fallback, portable summaries | Local synthetic coordinates | React build, animated playback, georeferenced map |

See [FINAL_STATUS.md](FINAL_STATUS.md) for exact outputs and remaining work.
