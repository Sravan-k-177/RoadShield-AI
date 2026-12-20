"""Typed local API for RoadShield's measured corridor results and optional jobs."""
import csv
import json
import threading
import uuid
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from roadshield.corridor import INTERVENTIONS, SCENARIOS, run_one
from roadshield.corridor_optimize import run as optimize_corridor
from roadshield.storage import location

PROJECT=Path(__file__).resolve().parent.parent
app=FastAPI(title="RoadShield AI",version="0.2.0")
app.add_middleware(CORSMiddleware,allow_origins=["http://127.0.0.1:8765","http://localhost:8765"],
                   allow_methods=["GET","POST"],allow_headers=["*"])
JOBS={}
RUN_LOCK=threading.Lock()


class SimulationRequest(BaseModel):
    intervention: Literal["existing_damage","resurfaced","widened","targeted_speed_signal","combined"]
    scenario: Literal["day","night_freight"]
    seed: int=Field(ge=1,le=1_000_000)


class JobResponse(BaseModel):
    schema_version: str="1.0"
    job_id: str
    status: str
    result: dict|list|None=None
    error: str|None=None


def envelope(data,source="executed SUMO or verified dataset",limitations=None):
    return {"schema_version":"1.0","provenance":source,"data":data,"limitations":limitations or []}


def read_json(name:str):
    try:return json.loads(location("results/"+name).read_text())
    except (OSError,RuntimeError):
        path=PROJECT/"submission/sample_data"/name
        if path.exists():return json.loads(path.read_text())
        raise HTTPException(503,"Result unavailable")


def read_csv(name:str):
    try:path=location("results/"+name)
    except (OSError,RuntimeError):path=PROJECT/"submission/sample_data"/name
    if not path.exists():raise HTTPException(503,"Result unavailable")
    with path.open(newline="") as inp:return list(csv.DictReader(inp))


@app.get("/")
def index():return FileResponse(PROJECT/"frontend/index.html")


@app.get("/api/health")
def health():
    try:location("results/corridor_comparison.csv");status="USB workspace available"
    except (OSError,RuntimeError):status="portable sample mode"
    return envelope({"status":"ok","storage":status})


@app.get("/api/config/default")
def default_config():return envelope(json.loads((PROJECT/"configs/scenarios.json").read_text()),"declared simulation assumptions")


@app.get("/api/scenarios")
def scenarios():return envelope(SCENARIOS,"declared simulation assumptions")


@app.get("/api/interventions")
def interventions():return envelope(INTERVENTIONS,"SUMO network definitions; cost tiers are assumptions")


@app.get("/api/results/latest")
def latest():return envelope(read_json("run_summary.json"),"executed corridor SUMO experiments")


@app.get("/api/results/comparison")
def comparison():return envelope(read_csv("comparison.csv"),"executed corridor SUMO experiments",
  ["SSM junction geometry warnings leave crossing conflict coverage incomplete"])


@app.get("/api/results/{run_id}")
def run_result(run_id:str):
    rows=read_csv("corridor_comparison.csv")
    item=next((r for r in rows if r.get("run_id")==run_id),None)
    if not item:raise HTTPException(404,"Run not found")
    return envelope(item,"executed corridor SUMO run")


@app.get("/api/results/{run_id}/conflicts")
def conflicts(run_id:str):
    rows=[r for r in read_csv("corridor_conflicts.csv") if r.get("run_id")==run_id]
    return envelope(rows,"SUMO SSM encounter log; deduplicated reciprocal encounters",
      ["Missing TTC/PET/DRAC values remain null or empty"])


@app.get("/api/results/{run_id}/network")
def network(run_id:str):
    row=next((r for r in read_csv("corridor_comparison.csv") if r.get("run_id")==run_id),None)
    if not row:raise HTTPException(404,"Run not found")
    intervention=row["intervention"]
    nodes=[{"id":i,"x":x,"y":y} for i,x,y in [("w",0,0),("m",700,0),("a",1300,0),("j",1600,0),("e",3000,0),("v",1600,-400),("f",1600,400)]]
    return envelope({"coordinate_system":"synthetic local metres","nodes":nodes,"intervention":intervention},
                    "executed SUMO synthetic network")


@app.get("/api/results/{run_id}/trajectory")
def trajectory(run_id:str):
    if not run_id.startswith("corridor_nosublane_") or "/" in run_id or ".." in run_id:
        raise HTTPException(400,"Invalid run ID")
    try:path=location(f"simulation/trajectories/{run_id}.fcd.xml")
    except (OSError,RuntimeError):raise HTTPException(503,"USB trajectory sample unavailable")
    if not path.exists():raise HTTPException(404,"Trajectory not retained for this run")
    samples=[];step=0
    for _,element in ET.iterparse(path,events=("end",)):
        if element.tag=="timestep":
            if step%10==0:
                t=float(element.get("time"))
                for vehicle in list(element)[:40]:
                    samples.append({"time_s":t,"id":vehicle.get("id"),"x_m":float(vehicle.get("x")),
                      "y_m":float(vehicle.get("y")),"speed_mps":float(vehicle.get("speed")),"class":vehicle.get("type")})
            step+=1;element.clear()
    return envelope(samples[:2000],"sampled actual SUMO FCD trajectory, local coordinates")


@app.get("/api/datasets")
def datasets():
    try:data=json.loads(location("results/data_manifest.json").read_text())
    except (OSError,RuntimeError):data=json.loads((PROJECT/"submission/sample_data/data_manifest.json").read_text())
    return envelope(data,"source metadata and verified local files")


@app.get("/api/models")
def models():return envelope({"indian":read_json("indian_crash_metrics.json"),
   "uk":read_json("uk_stats19_metrics.json"),"chennai":read_json("chennai_behaviour.json"),
   "corridor_surrogates":read_json("corridor_surrogate_metrics.json"),
   "junction_surrogates":read_json("surrogate_metrics.json")},"separate observed-data and simulation models")


@app.get("/api/validation")
def validation():return envelope(read_json("validation.json"),"executed training and fresh-seed simulation checks")


@app.get("/api/recommendations")
def recommendations():return envelope(read_json("recommendations.json"),"conditional simulation candidates")


@app.get("/api/explain")
def explain():
    try:return envelope(read_json("corridor_shap.json"),"native XGBoost TreeSHAP on 3 km corridor burden surrogate",
      ["Associations inside a model trained on 20 synthetic SUMO runs; not causal road safety effects."])
    except HTTPException:
        return envelope(read_json("sumo_shap.json"),"native XGBoost TreeSHAP on junction conflict surrogate",
          ["Associations inside a model trained on synthetic SUMO runs; not causal road safety effects."])


@app.get("/api/jobs/{job_id}",response_model=JobResponse)
def job(job_id:str):
    if job_id not in JOBS:raise HTTPException(404,"Job not found")
    return JobResponse(job_id=job_id,**JOBS[job_id])


def work(job_id,request:SimulationRequest):
    JOBS[job_id]={"status":"running","result":None,"error":None}
    try:
        with RUN_LOCK:
            summary,events=run_one(request.intervention,request.scenario,request.seed)
        JOBS[job_id]={"status":"completed","result":{"summary":summary,"conflict_events":len(events)},"error":None}
    except Exception as exc:
        JOBS[job_id]={"status":"failed","result":None,"error":str(exc)}


@app.post("/api/simulate",response_model=JobResponse)
def simulate(request:SimulationRequest):
    identifier=uuid.uuid4().hex
    JOBS[identifier]={"status":"queued","result":None,"error":None}
    threading.Thread(target=work,args=(identifier,request),daemon=True).start()
    return JobResponse(job_id=identifier,**JOBS[identifier])


def optimize_work(job_id):
    JOBS[job_id]={"status":"running","result":None,"error":None}
    try:
        with RUN_LOCK:
            result=optimize_corridor()
        JOBS[job_id]={"status":"completed","result":result,"error":None}
    except Exception as exc:
        JOBS[job_id]={"status":"failed","result":None,"error":str(exc)}


@app.post("/api/optimize",response_model=JobResponse)
def optimize():
    identifier=uuid.uuid4().hex
    JOBS[identifier]={"status":"queued","result":None,"error":None}
    threading.Thread(target=optimize_work,args=(identifier,),daemon=True).start()
    return JobResponse(job_id=identifier,**JOBS[identifier])
