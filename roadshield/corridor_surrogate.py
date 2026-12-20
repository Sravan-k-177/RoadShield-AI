"""Exploratory surrogate benchmarks on executed 3 km corridor runs."""
import csv
import json

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import Matern, WhiteKernel, ConstantKernel
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from .corridor import INTERVENTIONS, SCENARIOS
from .storage import location

FEATURES=["surface_speed","approach_speed","lanes","signal","truck_share"]
TARGETS=["weighted_burden_per_1000_vehicle_seconds","higher_conflicts_per_1000_vehicle_seconds",
  "passenger_travel_time_s","freight_travel_time_s","queue_vehicle_seconds","hard_braking_events","completion_fraction"]


def run():
    data=pd.read_csv(location("results/corridor_comparison.csv"))
    if len(data)!=20 or not (data.status=="completed").all():raise ValueError("Expected 20 completed corridor runs")
    for name in FEATURES:
        if name=="truck_share":data[name]=data.scenario.map(lambda s:SCENARIOS[s]["truck_share"])
        elif name=="signal":data[name]=data.intervention.map(lambda i:int(INTERVENTIONS[i]["junction"]=="traffic_light"))
        elif name=="lanes":data[name]=data.intervention.map(lambda i:INTERVENTIONS[i]["approach_lanes"])
        elif name=="surface_speed":data[name]=data.intervention.map(lambda i:INTERVENTIONS[i]["surface_speed"])
        elif name=="approach_speed":data[name]=data.intervention.map(lambda i:INTERVENTIONS[i]["approach_speed"])
    data.to_csv(location("results/simulation_training_dataset.csv"),index=False)
    groups=data.intervention+"|"+data.scenario
    train,test=next(GroupShuffleSplit(n_splits=1,test_size=.2,random_state=12).split(data,groups=groups))
    report={"dataset":"20 executed 3 km corridor SUMO runs", "distinct_configuration_groups":groups.nunique(),
      "validation":"Two of ten intervention-demand groups held out, repeated seeds kept together",
      "training_rows":len(train),"test_rows":len(test),"features":FEATURES,
      "warning":"Only ten distinct designs and incomplete SSM crossing coverage; models are exploratory, not validated for real-road decisions",
      "targets":{}}
    rows=[];prediction_rows=[];importance_rows=[]
    for target in TARGETS:
        y=data[target].to_numpy(float)
        baseline=np.repeat(y[train].mean(),len(test))
        stats={"mean_baseline_mae":float(mean_absolute_error(y[test],baseline)),
               "mean_baseline_rmse":float(np.sqrt(mean_squared_error(y[test],baseline)))}
        models={"gaussian_process":GaussianProcessRegressor(
                    kernel=ConstantKernel(1.0)*Matern(nu=1.5)+WhiteKernel(),normalize_y=True,random_state=12),
                "random_forest":RandomForestRegressor(n_estimators=100,max_depth=4,min_samples_leaf=2,n_jobs=2,random_state=12)}
        try:
            from xgboost import XGBRegressor
            models["xgboost"]=XGBRegressor(n_estimators=80,max_depth=2,learning_rate=.05,n_jobs=2,random_state=12)
        except ImportError:pass
        for name,model in models.items():
            pipeline=Pipeline([("scale",StandardScaler()),("model",model)])
            pipeline.fit(data.iloc[train][FEATURES],y[train])
            predicted=pipeline.predict(data.iloc[test][FEATURES])
            stats[name+"_mae"]=float(mean_absolute_error(y[test],predicted))
            stats[name+"_rmse"]=float(np.sqrt(mean_squared_error(y[test],predicted)))
            for position,actual,prediction in zip(test,y[test],predicted):
                prediction_rows.append({"target":target,"model":name,"run_id":data.iloc[position].run_id,
                  "configuration_group":groups.iloc[position],"actual":float(actual),"prediction":float(prediction)})
            if name=="xgboost":
                importance_rows.extend({"target":target,"feature":feature,"gain_proxy_importance":float(importance)}
                  for feature,importance in zip(FEATURES,model.feature_importances_))
            artifact=location(f"models/trained/corridor_{target}_{name}.joblib",True)
            if not artifact.exists():joblib.dump(pipeline,artifact,compress=3)
            rows.append({"target":target,"model":name,"mae":stats[name+"_mae"],"rmse":stats[name+"_rmse"]})
        rows.append({"target":target,"model":"mean_baseline","mae":stats["mean_baseline_mae"],"rmse":stats["mean_baseline_rmse"]})
        report["targets"][target]=stats
    location("results/corridor_surrogate_metrics.json").write_text(json.dumps(report,indent=2))
    with location("results/model_comparison.csv").open("w",newline="") as output:
        writer=csv.DictWriter(output,fieldnames=["target","model","mae","rmse"]);writer.writeheader();writer.writerows(rows)
    for file,values,fields in (("prediction_results.csv",prediction_rows,["target","model","run_id","configuration_group","actual","prediction"]),
                               ("feature_importance.csv",importance_rows,["target","feature","gain_proxy_importance"])):
        with location("results/"+file).open("w",newline="") as output:
            writer=csv.DictWriter(output,fieldnames=fields);writer.writeheader();writer.writerows(values)
    location("models/trained/corridor_surrogate_model_card.md").write_text(
      "# Exploratory corridor surrogate\n\nTraining: 20 actual SUMO runs on a synthetic 3 km corridor, ten distinct design-demand groups. "
      "Two groups held out with both seeds together. Inputs are pre-simulation design and assumed demand only. "
      "Targets are simulation conflict and mobility outcomes, not real injuries. Crossing SSM warnings and only ten distinct designs prevent real-road validation. "
      "See results/corridor_surrogate_metrics.json for target-specific MAE/RMSE versus mean baselines. Direct SUMO remains the decision basis.\n")
    return report


if __name__=="__main__":print(json.dumps(run(),indent=2))
