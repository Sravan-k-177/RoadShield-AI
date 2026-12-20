# Verification report · 20 December 2026

## Storage integrity

Read-only `lsblk`, `df` and `findmnt` inspection identified a writable ext4 USB partition, and this project created a unique workspace directory referenced only via untracked `.env` (`ROADSHIELD_STORAGE_ROOT`). All project USB paths were generated below that directory by `roadshield.storage.location`; existing pendrive file contents were not accessed, modified, moved or deleted. No formatting, partitioning, unmounting, sudo storage management or recursive permission operation was performed. At final check, the workspace occupied about 81 MB and the USB had about 75 GB free; the laptop root filesystem had about 2.1 GB free. See `FINAL_STATUS.md` for the latest measured storage figures.

## Data integrity

The Indian highway CSV and reconstructed Chennai files matched publisher Zenodo MD5 checksums. The 2024 UK STATS19 files came from the official Department for Transport links; the manifest records local SHA-256 checksums, actual sizes, columns, row counts and missing values. The Indian CSV has 3,253 parsed rows versus 3,257 described in the associated research. The small OSM query returned 182 local-road elements but no national highway in the box; it is not presented as the SUMO network. MoRTH/OpenCity and Kerala freight direct CSV/file endpoints returned HTTP 403; SPT requested an application, and the original Chennai host timed out. No contents or local count series were fabricated.

## Measured experiments and model checks

- Main 3 km left-hand corridor: 20 controlled runs, 5 designs × 2 demand assumptions × 2 comparable seeds; all requested trips completed and zero teleports. Twelve fresh-seed verification runs compared the baseline, resurfacing and widening. SUMO generated SSM TTC/PET/DRAC events and FCD samples. The main design comparison used standard lanes after a sublane sensitivity run produced many simulated collisions.
- Day scenario mean burden per 1,000 vehicle-seconds: damaged 0.439; resurfaced 0.633; widened 0.297. Night: 0.616; 0.696; 0.284. Fresh-seed widened checks passed the project’s simulation criterion for both scenarios. Extra width and cost tier were **assumed**, not surveyed.
- **Major measurement limit:** SUMO warned that it could not compute some SSM values due to bad internal lane geometry at junction `j`. Crossing events may be missed. Simulated collision codes are not observed road crashes. No field injury reduction can be claimed from these comparisons.
- Indian injury classification: first corridor trained, second held out. Logistic PR-AUC 0.536 vs 0.506 test prevalence, severe recall 0.799. The signal is weak; no nationwide claim.
- UK 2024 STATS19: one row per collision after safe vehicle/casualty aggregation, January–September training and October–December holdout. PR-AUC 0.323 vs 0.240 prevalence; UK-only.
- Chennai: two periods kept separate. IDM acceleration fit RMSE 1.095 m/s² vs 0.965 constant baseline on held-out period, so it was not deployed as a calibrated driver model.
- Corridor surrogates: GP, RF and XGBoost on 20 actual SUMO rows with grouped design-demand validation; ten distinct groups are too few for real-road predictive claims. Native XGBoost TreeSHAP and model metrics are saved as association diagnostics.

## Interface and deliverables

FastAPI served the actual-result dashboard and key GET routes successfully. A live POST simulation completed 70/70 trips. Streamlit is an eight-page fallback with the same measured summaries. The Card 01 PDF/DOCX was generated; the PDF is one page and covers eight required topics. Card 04 has exactly ten slides, an actual dashboard screenshot, measured numbers, explicit caveats and a PDF copy; the PPTX is below 50 MB. The demo script is 1:55; no MP4 is claimed. The final ZIP uses an explicit allowlist and excludes `.env`, `.venv`, raw datasets, model binaries, unrelated personal files and the USB directory. Tests and ZIP integrity are recorded in `FINAL_STATUS.md`.
