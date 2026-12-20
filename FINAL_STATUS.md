# RoadShield AI final status · 20 December 2026

## 1. Completed functionality

An isolated USB workspace, guarded storage paths and streamed data acquisition; verified dataset inventory; synthetic 3 km left-hand SUMO corridor with six motorized classes, two demand assumptions, five real design alternatives, SSM event parsing and reciprocal encounter deduplication; exposure, travel, queue and braking measures; transparent severity-weighted conflict heuristic; grouped simulation surrogate benchmarks; constrained enumeration and actual fresh-seed verification; FastAPI dashboard/API and eight-page Streamlit fallback; Card 01, Card 04, demo instructions and Card 02 ZIP.

## 2. Partially implemented functionality

Chennai movement statistics were extracted, but the IDM fit failed its holdout baseline, so SUMO uses declared class parameters. OSM geometry was queried but the extract did not contain a highway and was not converted to SUMO. The outcome surrogates are exploratory because only ten distinct design-demand groups were available. Cost and right-of-way constraints are relative assumptions. The main corridor uses standard lanes; a sublane sensitivity run was retained but is not the comparison basis. The dashboard has a static local road diagram and retained FCD API samples, but no vehicle animation playback.

## 3. Unimplemented functionality

No validated India-wide crash/fatality probability, field-validated conflict-to-injury model, observed road-level freight or passenger demand, pedestrian simulation, emergency vehicle/trauma access analysis, real highway geometry, land/cost survey, network diversion, Bayesian optimization, NSGA-II, LightGBM demand model, React build, video recording or external publication. These are research or pilot extensions, not hidden product features.

## 4. Datasets downloaded and used

- Indian highway crash CSV: 3,253 parsed individual crash rows, 35 columns, two corridors; used for conditional severity classification.
- Reconstructed Chennai trajectories: two XLSX parts plus PDF description, 108,452 valid movement observations after cleaning; used for empirical behaviour summaries and a failed IDM calibration test.
- 2024 UK STATS19 collision, vehicle and casualty CSVs: used for a separate collision-level UK-only severity experiment.
- OpenStreetMap Overpass extract: 182 local-road elements, downloaded for geometry investigation, **not** used as the SUMO corridor.
- SUMO output: 20 controlled main corridor runs plus 12 fresh-seed checks, all generated locally. An earlier 32-run junction sensitivity experiment remains separate.

File-level sizes, SHA-256, schemas, missing counts, licences and provenance are in `data_manifest.json` and `dataset_inventory.csv`. Raw datasets and trained binaries stay on the USB.

## 5. Dataset access failures

The original Technion Chennai host timed out. Kerala freight file metadata was visible but its public download returned HTTP 403. OpenCity MoRTH CSV access returned HTTP 403. SPT Chennai requires a researcher application. Indian media-reported fatal crash attributes were not publicly retrieved. Kerala police statistics and route-level freight/passenger counts were not integrated. No statistics or hourly labels were invented for these sources.

## 6. Models trained

Indian Logistic Regression, Random Forest and XGBoost conditional crash-severity classifiers; a separate UK logistic baseline; a Chennai IDM trial that failed baseline validation; GP, Random Forest and XGBoost regression models for seven SUMO outcome targets; native XGBoost TreeSHAP contributions for the simulation burden model. No freight demand model was trained.

## 7. Model validation metrics

Indian first-corridor train/second-corridor test: Logistic Regression severe recall **0.799**, precision **0.512**, F1 **0.624**, PR-AUC **0.536**, test severe prevalence **0.506**. RF PR-AUC **0.473** and XGBoost **0.492**. Discrimination is weak. UK 2024 temporal test: severe/fatal recall **0.619**, PR-AUC **0.323** versus prevalence **0.240**. Chennai IDM held-out acceleration RMSE **1.095** versus **0.965 m/s²** constant baseline: failed calibration. Corridor burden surrogate grouped test GP MAE **0.034**, RF **0.149**, XGBoost **0.040**, mean baseline **0.214**, on only four test runs from two held-out design-demand groups. These do not validate predictions outside the toy design set.

## 8. Actual simulation results

Twenty main comparisons: five designs × day/night freight assumptions × seeds 11 and 29. Every requested trip completed; zero teleports. Deduplicated SSM logs produced 680 events across main comparisons, including 554 following, 46 crossing and 80 SUMO simulated-collision flags. Day mean burden per 1,000 vehicle-seconds: damaged **0.439**, resurfaced **0.633**, widened **0.297**. Day mean passenger time: **246.7**, **213.8**, **201.7 s**. Night burden: **0.616**, **0.696**, **0.284**. Fresh-seed widened versus damaged: **0.455 → 0.220** day and **0.564 → 0.263** night. These are measured simulation surrogates with incomplete crossing coverage, not observed crash or injury effects. See USB `results/comparison.csv`, `results/corridor_conflicts.csv`, `results/recommendations.json` and portable `submission/sample_data`.

## 9. Tests passed

Twelve automated tests passed, including path traversal, crash target/leakage exclusions, actual network lane differences and left-hand flag, deterministic routes, SSM deduplication and missing values, exposure and feasibility checks, API envelope checks (including `/api/explain`), and a fresh end-to-end SUMO run. All 16 FastAPI dashboard GET routes (including `/api/explain` TreeSHAP contributions and portable sample fallback mode) returned HTTP 200 in live smoke testing, and a live POST was previously smoke-tested. The one-page idea PDF and ten-slide pitch were rendered and inspected.

## 10. Tests failed

No automated test failed in the final run. The **Chennai IDM validation failed its constant predictor comparison** and the SSM junction geometry probe reported repeated warnings; both are research validation limitations. Additional field validation remains absent.

## 11. Known limitations

SUMO warned of bad internal lane geometry at junction `j`; some crossing conflict measures may be missing. Opposing, pedestrian, roadside and close-passing lateral events are not comprehensively detected. The corridor and day/night counts are synthetic. No true cost, land, access or construction feasibility was measured. The conditional Indian classifier does not estimate whether a crash will occur, and the UK model is not transferable evidence for India. TreeSHAP is association, not causation. No before/after field outcomes were collected.

## 12. Storage usage

The USB workspace used about **81 MB** at the last audit, with about **75 GB** free on its mounted partition. The laptop root filesystem had about **2.0 GB** free. Raw data, simulation logs, model binaries and processing remain on USB; small source, docs, portable results and submission documents remain in the repository. No large CV archives were downloaded. Update these figures with `du -sh "$ROADSHIELD_STORAGE_ROOT"` and `df -h / "$ROADSHIELD_STORAGE_ROOT"` before upload.

## 13. External workspace location

Dedicated external workspace path configured only in untracked `.env` via `ROADSHIELD_STORAGE_ROOT` (omitted here to keep the repository portable). Existing pendrive contents outside the new workspace were not opened, moved, overwritten or deleted.

## 14. Exact run commands

From the repository root, with the current `.venv`, attached USB and `.env`:

```bash
PYTHONPATH=. .venv/bin/python scripts/acquire_priority.py --include-uk
PYTHONPATH=. .venv/bin/python run_experiment.py
PYTHONPATH=. .venv/bin/python train_models.py --module all
PYTHONPATH=. .venv/bin/python optimize.py
PYTHONPATH=. .venv/bin/python -m roadshield.report
PYTHONPATH=. .venv/bin/python scripts/finalize_data.py
PYTHONPATH=. .venv/bin/uvicorn backend.fastapi_app:app --host 127.0.0.1 --port 8765
PYTHONPATH=. .venv/bin/streamlit run app.py --server.headless true
PYTHONPATH=. .venv/bin/pytest -q
PYTHONPATH=. .venv/bin/python scripts/build_deliverables.py
PYTHONPATH=. .venv/bin/python scripts/package_submission.py
```

The packaging script intentionally refuses to overwrite an existing Card 02 ZIP. For future packaging, choose a fresh output path or move the project-owned previous ZIP **within the project** after review. The pitch PDF was created from PPTX with LibreOffice Impress. `README.md` has setup and endpoint details.

## 15. Submission artifact locations

`submission/Card_01_Idea_Submission.pdf`, editable `.docx`; `submission/Card_02_RoadShield_AI.zip`; `submission/Card_04_Pitch_Deck.pptx`, `.pdf`; `submission/demo_script.md`; `submission/demo_recording_checklist.md`; `submission/dashboard_actual.png`; this status file. No `Card_03_Demo_Video.mp4` exists and none is claimed.

## 16. Remaining manual actions

Add real team names and contributions, obtain/record a two-minute screen demo using the script, inspect the final documents, upload the submission files to Google Drive, set evaluator viewing and downloading permissions, copy the links into README section 7, and verify each in an incognito window. Seek real corridor counts, geometry, right-of-way, costs, pedestrian/field conflict validation and authorized data access before any authority-facing pilot claim.
