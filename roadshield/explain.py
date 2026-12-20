"""Native XGBoost TreeSHAP contributions for the simulation conflict proxy."""
import json

import joblib
import numpy as np
import pandas as pd
from xgboost import DMatrix

from .storage import location


def run():
    target="conflict_burden_per_1000_vehicle_seconds"
    pipeline=joblib.load(location(f"models/trained/sumo_{target}_xgboost.joblib"))
    data=pd.read_csv(location("simulation/experiments/results.csv"))
    data=data[data.status=="completed"].copy()
    features=["signal","speed_mps","truck_share","demand"]
    transformed=pipeline.named_steps["preprocess"].transform(data[features])
    names=pipeline.named_steps["preprocess"].get_feature_names_out().tolist()
    contributions=pipeline.named_steps["model"].get_booster().predict(DMatrix(transformed),pred_contribs=True)
    if contributions.shape[1]!=len(names)+1:
        raise ValueError("Unexpected TreeSHAP contribution shape")
    output={"model":"SUMO XGBoost conflict proxy surrogate", "method":"XGBoost native TreeSHAP",
      "mean_absolute_contribution":dict(zip(names,map(float,np.abs(contributions[:,:-1]).mean(axis=0)))),
      "example":{"design":data[features].iloc[0].to_dict(),
                 "base_value":float(contributions[0,-1]),
                 "feature_contributions":dict(zip(names,map(float,contributions[0,:-1]))),
                 "predicted_conflict_proxy":float(contributions[0].sum())},
      "interpretation":"Associations inside a model trained on synthetic SUMO designs; no causal claim or real-world injury effect."}
    location("results/sumo_shap.json").write_text(json.dumps(output,indent=2))
    return output


if __name__=="__main__":
    print(json.dumps(run(),indent=2))
