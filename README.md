# RoadShield AI

Severity-aware, human-centred road infrastructure optimization for Indian mixed-traffic highways. Built for the Road Safety Innovation Challenge and Hackathon 2027 (IIT Madras / CoERS / RBG Labs).

- **Primary theme:** Safer Speeds on Rural Roads and Highways
- **Secondary theme:** Protecting Two-Wheeler Riders and Pedestrians
- **Scope:** Infrastructure decision-support prototype combining real crash/trajectory research tracks with a reproducible 3 km left-hand Eclipse SUMO corridor digital twin.

> Simulated conflicts are surrogate indicators (`urgency × potential consequence` per 1,000 vehicle-seconds), not observed crashes or fatality probabilities. Observed real-world datasets, declared assumptions, and SUMO simulation outputs are kept strictly separate throughout.

---

## Quick Start (No External Drive Required)

Compact derived results are bundled under `submission/sample_data/`, so both dashboards and read-only API routes run immediately after cloning.

```bash
git clone https://github.com/Sravan-k-177/RoadShield-AI.git
cd RoadShield-AI

python3 -m venv .venv
source .venv/bin/activate
pip install --no-cache-dir -r requirements.txt

# Option A: FastAPI dashboard + REST API (http://127.0.0.1:8765)
PYTHONPATH=. uvicorn backend.fastapi_app:app --host 127.0.0.1 --port 8765

# Option B: 8-page Streamlit app (http://127.0.0.1:8501)
PYTHONPATH=. streamlit run app.py --server.headless true
```

---

## Full Reproduction (End-to-End Pipeline)

Running new downloads, SUMO simulations, and model training requires:

- Python 3.12+ (developed on Python 3.14)
- Eclipse SUMO / `netconvert` 1.29 (`eclipse-sumo` is included in `requirements.txt`, or reuse system binaries)
- A dedicated **new writable workspace directory** with at least **10 GB free** (e.g., an external USB drive) configured via `ROADSHIELD_STORAGE_ROOT`
- LibreOffice Impress (optional, only to convert generated `.pptx` decks to `.pdf`)

### 1. Configure isolated storage

```bash
cp .env.example .env
# Edit .env and set:
# ROADSHIELD_STORAGE_ROOT=/absolute/path/to/a/new/empty/workspace
```

`roadshield/storage.py` enforces path containment inside `ROADSHIELD_STORAGE_ROOT`, refuses path traversal/symlinks, and checks the 10 GB free-space buffer before new simulations.

### 2. Acquire public datasets

```bash
PYTHONPATH=. python scripts/acquire_priority.py --include-uk
PYTHONPATH=. python scripts/finalize_data.py
```

Raw downloads are streamed directly into `$ROADSHIELD_STORAGE_ROOT/data/raw/` and excluded from Git. Sources that returned HTTP 403, timed out, or required an application are logged honestly in `data_manifest.json` and `data/sources.md`.

### 3. Run SUMO corridor simulations

```bash
PYTHONPATH=. python run_experiment.py
```

Generates five left-hand network designs (`existing_damage`, `resurfaced`, `widened`, `targeted_speed_signal`, `combined`) via `netconvert`, runs 20 controlled simulations (5 designs × 2 demand assumptions × seeds `11`, `29`), and extracts deduplicated SSM events (`TTC`, `PET`, `DRAC`).

### 4. Train models and explainability diagnostics

```bash
PYTHONPATH=. python train_models.py --module all
# Or individually: --module corridor | indian | chennai | uk
```

- `corridor`: GP (Matérn), Random Forest, and XGBoost outcome surrogates on the 20 SUMO runs (grouped holdout by design-demand pair) + native XGBoost TreeSHAP.
- `indian`: Logistic Regression, Random Forest, and XGBoost conditional crash-severity classifiers (first corridor train, second corridor test).
- `chennai`: Empirical vehicle-class kinematics + IDM calibration check (first 15 min train, second 15 min test).
- `uk`: Separate UK STATS19 2024 temporal holdout baseline (Jan–Sep train, Oct–Dec test).

### 5. Rank designs and verify on fresh seeds

```bash
PYTHONPATH=. python optimize.py
PYTHONPATH=. python -m roadshield.report
PYTHONPATH=. python scripts/finalize_data.py
```

Checks completion (≥ 95%), zero teleports, assumed right-of-way width (`≤ 3.2 m`), and relative cost tier, then re-runs baseline, resurfacing, and the winning candidate on fresh seeds (`47`, `59`).

### 6. Run tests

```bash
PYTHONPATH=. pytest -q
```

### 7. Regenerate submission documents and pitch deck

```bash
# Card 01 (PDF + DOCX) and baseline deliverables
PYTHONPATH=. python scripts/build_deliverables.py

# Refined 10-slide 16:9 editorial pitch deck (Card 04 PPTX)
PYTHONPATH=. python scripts/build_editorial_deck.py

# Convert PPTX to PDF (requires LibreOffice)
libreoffice --headless --convert-to pdf --outdir submission submission/Card_04_Pitch_Deck.pptx

# Build clean Card 02 archive (refuses to overwrite an existing ZIP)
PYTHONPATH=. python scripts/package_submission.py
```

---

## Repository Structure

```text
RoadShield-AI/
├── app.py                        # 8-page Streamlit interface
├── run_experiment.py             # Runs 20 controlled SUMO corridor experiments
├── train_models.py               # Trains corridor, Indian, Chennai & UK tracks
├── optimize.py                   # Constrained ranking + fresh-seed SUMO checks
├── requirements.txt              # Pinned Python dependencies
├── .env.example                  # Template for ROADSHIELD_STORAGE_ROOT
├── DATA_CONTRACT.md              # API schema & metric definitions
├── STATUS.md / FINAL_STATUS.md   # Implementation status & verification audit
├── configs/                      # Corridor & demand assumptions (JSON)
├── data/sources.md               # Dataset provenance, licences & access gaps
├── data_manifest.json            # File-level checksums, sizes & schemas
├── dataset_inventory.csv         # Tabular dataset inventory
├── dataset_quality_report.md     # Quality & leakage audit
├── backend/
│   ├── fastapi_app.py            # FastAPI server & async simulation jobs
│   └── main.py                   # Lightweight HTTP fallback
├── frontend/index.html           # FastAPI single-page dashboard
├── roadshield/                   # Core simulation, ML, optimization & storage
├── scripts/                      # Acquisition, deck/doc builders & packager
├── submission/
│   ├── sample_data/              # Portable derived CSV/JSON results
│   ├── screenshots/              # Captured FastAPI & Streamlit screenshots
│   ├── idea_submission.md        # Source text for Card 01
│   ├── demo_script.md            # 1:55 demo recording script
│   ├── demo_recording_checklist.md
│   └── verification_report.md
└── tests/                        # Unit, API, storage & live SUMO tests
```

---

## Results Summary

### 3 km corridor simulation (20 controlled runs, 0 teleports, 100% completion)

| Scenario | Design | Sim. Collisions | Burden / 1,000 veh-s | Passenger Time | Freight Time |
|---|---|---:|---:|---:|---:|
| Day | `existing_damage` | 4.0 | 0.439 | 246.7 s | 236.4 s |
| Day | `resurfaced` | 4.5 | 0.633 | 213.8 s | 208.0 s |
| Day | `widened` (+3.2 m*) | 0.0 | 0.297 | 201.7 s | 203.5 s |
| Day | `targeted_speed_signal` | 11.0 | 1.115 | 212.4 s | 216.6 s |
| Day | `combined` | 0.0 | 0.554 | 214.3 s | 216.7 s |
| Night | `existing_damage` | 5.0 | 0.616 | 249.4 s | 257.3 s |
| Night | `resurfaced` | 4.0 | 0.696 | 211.9 s | 217.3 s |
| Night | `widened` (+3.2 m*) | 0.0 | 0.284 | 200.8 s | 202.2 s |
| Night | `targeted_speed_signal` | 11.5 | 1.359 | 213.3 s | 220.1 s |
| Night | `combined` | 0.0 | 0.687 | 210.8 s | 216.2 s |

Fresh-seed verification (seeds `47`, `59`) for `widened` vs. `existing_damage`:
- **Day:** burden `0.455 → 0.220`, passenger time `250.4 → 194.8 s`
- **Night:** burden `0.564 → 0.263`, freight time `257.7 → 207.4 s`

*\*Extra width (3.2 m) and relative cost tiers are declared assumptions, not surveyed right-of-way or contractor quotes.*

### Model validation (non-random holdouts)

| Track | Validation Split | Key Measured Result | Verdict |
|---|---|---|---|
| Indian highway crashes (`3,253` rows) | Corridor 1 → Corridor 2 | LogReg acc `51.4%`, recall `0.799`, PR-AUC `0.536` (prev. `0.506`) | Weak cross-corridor signal; not deployed |
| UK STATS19 2024 (`100,927` rows) | Jan–Sep → Oct–Dec | Recall `0.619`, PR-AUC `0.323` (prev. `0.240`) | UK-only benchmark |
| Chennai IDM (`82,352` pairs) | Period 1 → Period 2 | RMSE `1.095` vs. `0.965 m/s²` constant baseline | Failed baseline; excluded |
| Corridor surrogates (`20` runs) | Grouped (16 train / 4 test) | Burden MAE: GP `0.034`, XGB `0.040`, RF `0.149`, mean `0.214` | Exploratory; always re-verified in SUMO |

Full tables and metrics are in `submission/sample_data/model_metrics.json`, `submission/sample_data/comparison.csv`, and `submission/sample_data/validation.json`.

---

## API Endpoints

Served by `backend/fastapi_app.py` (see `DATA_CONTRACT.md` for response schemas):

- `GET /` — web dashboard
- `GET /api/health`, `/api/config/default`, `/api/scenarios`, `/api/interventions`
- `GET /api/results/latest`, `/api/results/comparison`
- `GET /api/results/{run_id}`, `/api/results/{run_id}/conflicts`, `/api/results/{run_id}/network`, `/api/results/{run_id}/trajectory`
- `GET /api/datasets`, `/api/models`, `/api/validation`, `/api/recommendations`, `/api/explain`
- `POST /api/simulate`, `POST /api/optimize`, `GET /api/jobs/{job_id}`

---

## Known Limitations

- SUMO reported internal lane geometry warnings at junction `j`, so crossing-conflict coverage is incomplete.
- No pedestrian/cyclist simulation, opposing-lane lateral close-passing detection, or trauma-access modelling yet.
- Day/night demand and truck shares (10% / 35%) are declared assumptions pending route-level counts.
- OpenCity MoRTH 2024 CSV and Kerala check-post freight downloads returned HTTP 403; Technion Chennai timed out; SPT Chennai requires an application. No figures were fabricated for unavailable files.
- `widened` is a simulation-feasible candidate only — not construction-ready without land survey, engineering design, and field conflict validation.

---

## Data Sources & Licences

See [data/sources.md](data/sources.md), [data_manifest.json](data_manifest.json), and [dataset_inventory.csv](dataset_inventory.csv).

- Indian highway accident dataset: Zenodo `10.5281/zenodo.7773156` (CC BY 4.0)
- Reconstructed Chennai trajectories: Zenodo `10.5281/zenodo.18341896` (CC BY 4.0)
- UK DfT STATS19 2024: Open Government Licence v3.0
- OpenStreetMap extract: ODbL 1.0 (not used as the SUMO corridor)

---

## Team

- **Kota Sravan** — Solo participant (research, SUMO simulation, machine learning, backend API, frontend dashboards, documentation, and presentation).
