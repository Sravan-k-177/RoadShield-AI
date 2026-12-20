"""Separate UK STATS19 collision severity baseline; one record per collision."""
import json

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, f1_score, precision_score, recall_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from .storage import location

FEATURES=["hour","day_of_week","road_type","speed_limit","junction_detail","junction_control",
          "light_conditions","weather_conditions","road_surface_conditions","urban_or_rural_area",
          "number_of_vehicles","distinct_vehicle_types"]


def run():
    base="data/raw/stats19/"
    collision=pd.read_csv(location(base+"collision-2024.csv"),usecols=["collision_index","date","time"]+FEATURES[1:-1],
                          dtype={"collision_index":"string"},low_memory=False)
    vehicle=pd.read_csv(location(base+"vehicle-2024.csv"),usecols=["collision_index","vehicle_type"],
                        dtype={"collision_index":"string"},low_memory=False)
    casualty=pd.read_csv(location(base+"casualty-2024.csv"),usecols=["collision_index","casualty_severity"],
                         dtype={"collision_index":"string"},low_memory=False)
    if collision.collision_index.duplicated().any():
        raise ValueError("Collision table is not unique")
    vehicle_types=vehicle.groupby("collision_index").vehicle_type.nunique().rename("distinct_vehicle_types")
    severity=casualty.groupby("collision_index").casualty_severity.min().rename("worst_casualty_severity")
    data=collision.join(vehicle_types,on="collision_index",validate="one_to_one")
    data=data.join(severity,on="collision_index",validate="one_to_one")
    if len(data)!=len(collision): raise ValueError("Join duplicated collisions")
    data["date_parsed"]=pd.to_datetime(data.date,dayfirst=True,errors="coerce")
    data["hour"]=pd.to_numeric(data.time.astype(str).str[:2],errors="coerce")
    data=data[data.worst_casualty_severity.isin([1,2,3])&data.date_parsed.notna()].copy()
    data["serious_or_fatal"]=(data.worst_casualty_severity<=2).astype(int)
    train=data.date_parsed.dt.month<=9
    test=~train
    if train.sum()<1000 or test.sum()<100:
        raise ValueError("Insufficient temporal split")
    x=data[FEATURES].astype("string").replace({"<NA>":pd.NA})
    y=data.serious_or_fatal
    pipeline=Pipeline([("encode",ColumnTransformer([("categorical",Pipeline([
       ("impute",SimpleImputer(strategy="most_frequent")),
       ("onehot",OneHotEncoder(handle_unknown="ignore"))]),FEATURES)])),
       ("model",LogisticRegression(max_iter=300,class_weight="balanced"))])
    pipeline.fit(x.loc[train],y.loc[train])
    probabilities=pipeline.predict_proba(x.loc[test])[:,1]
    actual=y.loc[test]
    metrics={"rows":len(data),"train_rows":int(train.sum()),"test_rows":int(test.sum()),
      "validation":"January-September 2024 training; October-December 2024 test",
      "target":"At least one serious or fatal casualty in a police-reported personal-injury collision",
      "features":FEATURES,"joins":"Vehicle types and worst casualty severity aggregated by collision_index before one-to-one joins",
      "serious_or_fatal_recall":float(recall_score(actual,probabilities>=.5)),
      "precision":float(precision_score(actual,probabilities>=.5)),
      "f1":float(f1_score(actual,probabilities>=.5)),
      "pr_auc":float(average_precision_score(actual,probabilities)),
      "brier":float(brier_score_loss(actual,probabilities)),
      "test_prevalence":float(actual.mean()),
      "limitations":["Great Britain data, not validated for India", "Only police-reported personal-injury collisions",
        "Predicts severity conditional on a recorded injury collision, not crash occurrence"]}
    location("results/uk_stats19_metrics.json").write_text(json.dumps(metrics,indent=2))
    artifact=location("models/trained/uk_stats19_logistic.joblib",True)
    if not artifact.exists():joblib.dump(pipeline,artifact,compress=3)
    location("models/trained/uk_stats19_model_card.md").write_text(
      "# UK STATS19 research baseline\n\nSource: UK Department for Transport 2024 collision, vehicle and casualty files. "
      "Each row is one injury collision; vehicle and casualty tables were aggregated before joining. "
      "Outcome: any serious or fatal casualty. Training: January to September; test: October to December 2024. "
      "This model is not validated for India and cannot estimate occurrence of crashes. See results/uk_stats19_metrics.json.\n")
    return metrics


if __name__=="__main__":
    print(json.dumps(run(),indent=2))
