"""Feasibility-first enumeration and independent SUMO verification."""
import json

import numpy as np
import pandas as pd

from .simulate import run_one
from .storage import location


def run():
    prior_path=location("results/optimization.json")
    prior=json.loads(prior_path.read_text()) if prior_path.exists() else {"scenarios":[]}
    data=pd.read_csv(location("simulation/experiments/results.csv"))
    data=data[data.status=="completed"].copy()
    data["completion"]=data.completed_trips/data.requested_trips
    data["conflict_rate"]=1000*data.severity_weighted_conflict_proxy/data.vehicle_seconds_exposure
    result={"selection":"Constrained enumeration of measured designs; safety proxy first, then passenger and freight mobility",
      "feasibility":{"minimum_completion":0.95,"maximum_mean_passenger_time_s":90},"scenarios":[],
      "limitations":["No real crash outcomes or calibrated demand counts", "Conflict proxy observes close following, not all crossing conflicts", "Junction is idealized and not the downloaded OSM network", "Economic cost, accessibility and physical feasibility of actual corridors were not evaluated"]}
    for (demand,truck),subset in data.groupby(["demand","truck_share"]):
        summary=subset.groupby(["signal","speed_mps"],as_index=False).agg(
            conflict_rate=("conflict_rate","mean"),completion=("completion","mean"),
            passenger_time=("passenger_travel_time_s","mean"),
            freight_time=("freight_travel_time_s","mean"),brakes=("hard_braking_events","mean"))
        feasible=summary[(summary.completion>=.95)&(summary.passenger_time<=90)]
        record={"demand":demand,"truck_share":float(truck),"evaluated_designs":summary.to_dict(orient="records")}
        if feasible.empty:
            record["status"]="no_feasible_tested_design"
        else:
            selected=feasible.sort_values(["conflict_rate","passenger_time","freight_time"]).iloc[0]
            design={"signal":int(selected.signal),"speed_mps":int(selected.speed_mps),
                    "truck_share":float(truck),"demand":demand}
            record["status"]="selected_for_verification"
            record["selected"]={k:float(v) if isinstance(v,(np.floating,np.integer)) else v for k,v in selected.to_dict().items()}
            record["verification"]=[]
            for seed in (47,59):
                previous=next((v for s in prior["scenarios"]
                   if s["demand"]==demand and s["truck_share"]==float(truck)
                   for v in s.get("verification",[]) if v.get("seed")==seed
                   and all(v.get(k)==value for k,value in design.items()) and v.get("status")=="completed"),None)
                if previous: record["verification"].append(previous)
                else:
                    try: record["verification"].append(run_one(design,seed))
                    except Exception as exc: record["verification"].append({"seed":seed,"status":"failed","error":str(exc)})
            verified=[v for v in record["verification"] if v.get("status")=="completed"]
            record["status"]=("verified_simulation_constraints" if len(verified)==2 and all(
              v["completed_trips"]/v["requested_trips"]>=.95 for v in verified)
              else "verification_failed")
        result["scenarios"].append(record)
        location("results/optimization.json").write_text(json.dumps(result,indent=2))
    return result


if __name__=="__main__":
    print(json.dumps(run(),indent=2))
