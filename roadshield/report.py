"""Consolidate measured outputs and model cards for UI and submission."""
import json
import shutil

import joblib
import numpy as np
import pandas as pd
from xgboost import DMatrix

from .storage import location


def run():
    names={"indian_crash":"indian_crash_metrics.json","uk_stats19":"uk_stats19_metrics.json",
      "chennai_behaviour":"chennai_behaviour.json","corridor_surrogates":"corridor_surrogate_metrics.json",
      "junction_surrogates":"surrogate_metrics.json"}
    metrics={name:json.loads(location("results/"+filename).read_text()) for name,filename in names.items()}
    location("results/model_metrics.json").write_text(json.dumps(metrics,indent=2))
    location("results/calibration_report.json").write_text(json.dumps(metrics["chennai_behaviour"],indent=2))
    shutil.copyfile(location("results/corridor_conflicts.csv"),location("results/conflicts.csv"))
    pipe=joblib.load(location("models/trained/corridor_weighted_burden_per_1000_vehicle_seconds_xgboost.joblib"))
    data=pd.read_csv(location("results/simulation_training_dataset.csv"))
    cols=metrics["corridor_surrogates"]["features"]
    transformed=pipe.named_steps["scale"].transform(data[cols])
    contributions=pipe.named_steps["model"].get_booster().predict(DMatrix(transformed),pred_contribs=True)
    explanation={"model":"3 km corridor XGBoost burden surrogate","method":"native XGBoost TreeSHAP",
      "mean_absolute_contribution":dict(zip(cols,map(float,np.abs(contributions[:,:-1]).mean(axis=0)))),
      "example":{"run_id":data.iloc[0].run_id,"base_value":float(contributions[0,-1]),
         "feature_contributions":dict(zip(cols,map(float,contributions[0,:-1]))),
         "prediction":float(contributions[0].sum())},
      "caveat":"Ten distinct simulated design-demand groups; explanations describe model associations, not causal road safety effects."}
    location("results/corridor_shap.json").write_text(json.dumps(explanation,indent=2))
    return metrics


if __name__=="__main__":
    run();print("Consolidated RoadShield metrics and native TreeSHAP saved")
