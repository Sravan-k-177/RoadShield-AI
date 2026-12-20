"""Compare small-data simulation surrogates with design-group validation."""
import json

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import Matern, WhiteKernel, ConstantKernel
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from .storage import location

FEATURES=["signal","speed_mps","truck_share","demand"]
TARGETS=["severity_weighted_conflict_proxy","higher_severity_conflict_proxy",
         "passenger_travel_time_s","freight_travel_time_s","queue_vehicle_seconds",
         "completed_trips","hard_braking_events"]


def run():
    data=pd.read_csv(location("simulation/experiments/results.csv"))
    data=data[data.status=="completed"].copy()
    if len(data)<20:
        raise ValueError("Too few successful SUMO runs")
    data["completion_fraction"]=data.completed_trips/data.requested_trips
    data["conflict_burden_per_1000_vehicle_seconds"]=1000*data.severity_weighted_conflict_proxy/data.vehicle_seconds_exposure
    data["high_conflicts_per_1000_vehicle_seconds"]=1000*data.higher_severity_conflict_proxy/data.vehicle_seconds_exposure
    data["hard_brakes_per_1000_vehicle_seconds"]=1000*data.hard_braking_events/data.vehicle_seconds_exposure
    targets=["conflict_burden_per_1000_vehicle_seconds","high_conflicts_per_1000_vehicle_seconds",
       "passenger_travel_time_s","freight_travel_time_s","queue_vehicle_seconds",
       "completion_fraction","hard_brakes_per_1000_vehicle_seconds"]
    groups=data[FEATURES].astype(str).agg("|".join,axis=1)
    split=GroupShuffleSplit(n_splits=1,test_size=.25,random_state=7)
    train,test=next(split.split(data,groups=groups))
    preprocessor=ColumnTransformer([("num",StandardScaler(),["signal","speed_mps","truck_share"]),
       ("demand",OneHotEncoder(handle_unknown="ignore",sparse_output=False),["demand"])])
    report={"runs":len(data),"distinct_designs":groups.nunique(),"validation":"25% held-out designs; repeated seeds grouped",
      "measures":"SUMO-derived surrogate conflict and mobility measures, not observed crashes",
      "targets":{},"synthetic_assumptions":["Four-arm idealized junction", "Day and night arrival gaps are assumptions", "Truck share 10% or 30% is an assumption", "No observed crash conversion factor"]}
    for target in targets:
        subset=data[target].notna().to_numpy()
        tr=np.array([i for i in train if subset[i]])
        te=np.array([i for i in test if subset[i]])
        if len(tr)<8 or len(te)<2: continue
        y=data[target].to_numpy(float)
        estimators={"gaussian_process":GaussianProcessRegressor(kernel=ConstantKernel(1.0)*Matern(nu=1.5)+WhiteKernel(),
                normalize_y=True,random_state=7,n_restarts_optimizer=0),
            "random_forest":RandomForestRegressor(n_estimators=80,max_depth=5,min_samples_leaf=2,n_jobs=2,random_state=7)}
        try:
            from xgboost import XGBRegressor
            estimators["xgboost"]=XGBRegressor(n_estimators=70,max_depth=2,learning_rate=.05,n_jobs=2,random_state=7)
        except ImportError: pass
        scores={"mean_baseline_mae":float(mean_absolute_error(y[te],np.repeat(np.mean(y[tr]),len(te))))}
        for name,model in estimators.items():
            pipe=Pipeline([("preprocess",preprocessor),("model",model)])
            pipe.fit(data.iloc[tr][FEATURES],y[tr])
            pred=pipe.predict(data.iloc[te][FEATURES])
            scores[name+"_mae"]=float(mean_absolute_error(y[te],pred))
            artifact=location(f"models/trained/sumo_{target}_{name}.joblib",True)
            if not artifact.exists(): joblib.dump(pipe,artifact,compress=3)
        report["targets"][target]=scores
    location("results/surrogate_metrics.json").write_text(json.dumps(report,indent=2))
    location("models/trained/sumo_surrogate_model_card.md").write_text(
      "# SUMO surrogate model card\n\nTraining data: actual RoadShield SUMO experiment outputs on an idealized four-arm junction. "
      "Targets are simulated conflict and mobility measures, not real-world casualties. "
      "Repeated seeds of a design are held together in validation. Only 16 designs were tested, so uncertainty and transfer to real roads are poorly established. "
      "Compare each held-out MAE against the mean baseline in results/surrogate_metrics.json before use.\n")
    return report


if __name__=="__main__":
    print(json.dumps(run(),indent=2))
