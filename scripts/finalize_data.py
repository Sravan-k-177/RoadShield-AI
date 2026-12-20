"""Refresh evidence and copy only small reports for a pendrive-free review."""
import json
import shutil
from pathlib import Path

from roadshield.inventory import write_manifest
from roadshield.storage import location

statuses={"chennai_original":"source_host_timeout",
          "kerala_freight":"public_file_HTTP_403",
          "morth_2024":"OpenCity_direct_download_HTTP_403",
          "indian_fatal_media":"public_file_access_unverified",
          "spt_chennai":"access_application_required","kerala_police":"not_integrated",
          "freight_passenger_context":"no_route_level_counts",
          "sumo_corridor":"generated_locally"}
used={"indian_highway","chennai_reconstructed","stats19_2024","sumo_corridor"}
entries=write_manifest(statuses,used)
project=Path(__file__).resolve().parent.parent
out=project/"submission/sample_data"
out.mkdir(parents=True,exist_ok=True)
names=["data_manifest.json","indian_crash_metrics.json","chennai_behaviour.json",
       "surrogate_metrics.json","optimization.json","uk_stats19_metrics.json","sumo_shap.json",
       "run_summary.json","recommendations.json","validation.json","limitations.json","corridor_run_summary.json",
       "corridor_surrogate_metrics.json","model_metrics.json","calibration_report.json","corridor_shap.json"]
for name in names:
    src=location("results/"+name)
    if src.exists(): shutil.copyfile(src,out/name)
for name in ["comparison.csv","corridor_comparison.csv","corridor_conflicts.csv","conflicts.csv",
             "model_comparison.csv","simulation_training_dataset.csv","feature_importance.csv",
             "prediction_results.csv","experiment_report.md"]:
    src=location("results/"+name)
    if src.exists():shutil.copyfile(src,out/name)
shutil.copyfile(location("results/data_manifest.json"),project/"data_manifest.json")
for name in ["dataset_inventory.csv","dataset_quality_report.md"]:
    shutil.copyfile(location("results/"+name),project/"submission"/name)
    shutil.copyfile(location("results/"+name),project/name)
print([(x["name"],x["status"],len(x["files"])) for x in entries])
