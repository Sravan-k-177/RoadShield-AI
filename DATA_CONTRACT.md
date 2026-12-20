# RoadShield data contract · version 1.0

The FastAPI server at `http://127.0.0.1:8765` returns JSON envelopes `{schema_version, provenance, data, limitations}` for GET routes. `data` contains actual executed corridor results or verified dataset metadata, except config/scenario/intervention endpoints, which contain declared assumptions. Missing SSM metrics are `null` in structured event files; CSV transport represents them as empty cells. A zero means an actually counted zero.

| Endpoint | `data` | Source |
|---|---|---|
| `GET /api/health` | status and USB or portable mode | runtime |
| `GET /api/config/default` | legacy junction assumptions | declared assumptions |
| `GET /api/scenarios` | day, night freight input gaps and truck share | declared assumptions |
| `GET /api/interventions` | five corridor network designs, assumed cost/width | SUMO network definitions |
| `GET /api/results/latest` | run count, scenario/design names | executed SUMO summary |
| `GET /api/results/comparison` | 10 scenario-design rows with seed means | 20 executed SUMO runs |
| `GET /api/results/{run_id}` | one run summary | executed SUMO |
| `GET /api/results/{run_id}/conflicts` | deduplicated SSM event rows | SUMO SSM |
| `GET /api/results/{run_id}/network` | synthetic local-metre node coordinates | network config |
| `GET /api/results/{run_id}/trajectory` | sampled retained FCD points; 404 if absent | executed SUMO |
| `GET /api/datasets` | inventory entries | verified metadata and local files |
| `GET /api/models` | separated Indian, UK, Chennai and junction model reports | model evaluations |
| `GET /api/validation`, `/api/recommendations` | comparison checks, conditional candidate | executed SUMO |
| `GET /api/explain` | native XGBoost TreeSHAP contributions for the corridor burden surrogate | model explanation diagnostics |
| `POST /api/simulate` | job id; body `{intervention, scenario, seed}` | new actual SUMO run |
| `POST /api/optimize` | job id; no body | measured-design ranking and recheck |
| `GET /api/jobs/{job_id}` | `{schema_version, job_id, status, result, error}` | local in-process job |

`run_id` uses `corridor_nosublane_{intervention}_{scenario}_{seed}`. Scenario values: `day`, `night_freight`. Intervention values: `existing_damage`, `resurfaced`, `widened`, `targeted_speed_signal`, `combined`. Seeds must be positive, at most 1,000,000 and unused for one-off runs. The `/api/results/...` archive contains the controlled runs; a new one-off job returns its summary through `/api/jobs/{job_id}` but is not silently added to the comparison.

Core metrics: requested, departed, undeparted, completed and unfinished trips are counts; completion fraction is completed/requested; passenger and freight travel times are seconds; queue duration is vehicle-seconds; exposure is vehicle-seconds and vehicle-km; severity-weighted burden is unitless heuristic sum, normalized by 1,000 vehicle-seconds; higher-potential conflict counts use declared thresholds. `simulated_collisions` are SUMO event flags, **not observed crashes**. SSM warned of internal junction geometry problems, so crossing coverage is incomplete. No outcome estimates real-world fatality probability.

The browser frontend is one static HTML file served by the API. Streamlit reads the same results or portable summary files. The sample bundle is marked as executed archived results; it is never substituted for a failed live simulation.
