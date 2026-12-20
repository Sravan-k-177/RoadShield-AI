"""Machine-readable provenance from files actually present on the USB."""
import csv
import hashlib
import json
from datetime import date
from pathlib import Path

import pandas as pd

from .storage import location, root

CATALOG = {
 "indian_highway": {"source":"https://zenodo.org/records/7773156", "doi":"10.5281/zenodo.7773156", "license":"CC BY 4.0", "geography":"Pune-Solapur and Barwa-Adda-Panagarh, India", "period":"2013-2019", "purpose":"Indian crash severity research"},
 "chennai_original": {"source":"https://toledo.net.technion.ac.il/mixed-traffic-trajectory-data/", "doi":None, "license":"Citation requested; redistribution terms not confirmed", "geography":"Chennai urban arterial", "period":"2014-02-13, two 15-minute periods", "purpose":"Vehicle behaviour calibration"},
 "chennai_reconstructed": {"source":"https://zenodo.org/records/18341896", "doi":"10.5281/zenodo.18341896", "license":"CC BY 4.0", "geography":"Chennai urban arterial", "period":"2014-02-13, two 15-minute periods", "purpose":"Vehicle behaviour calibration"},
 "kerala_freight": {"source":"https://data.mendeley.com/datasets/3frvmbctjm/1", "doi":"10.17632/3frvmbctjm.1", "license":"CC BY 4.0", "geography":"Kerala check posts", "period":"Historical; inspect file", "purpose":"Freight demand context"},
 "morth_2024": {"source":"https://data.opencity.in/dataset/road-accidents-in-india-2024", "doi":None, "license":"Public Domain per OpenCity listing", "geography":"India", "period":"2024 (some tables compare 2023)", "purpose":"Scenario prioritization"},
 "stats19_2024": {"source":"https://www.gov.uk/government/statistical-data-sets/road-safety-open-data", "doi":None, "license":"Open Government Licence v3.0", "geography":"Great Britain", "period":"2024", "purpose":"Separate UK injury research"},
 "osm_corridor": {"source":"https://www.openstreetmap.org/copyright", "doi":None, "license":"ODbL 1.0", "geography":"Selected Indian corridor", "period":"Download date", "purpose":"Road geometry"},
 "indian_fatal_media": {"source":"https://data.mendeley.com/datasets/bc5sv6wnd9/7", "doi":"10.17632/bc5sv6wnd9.7", "license":"CC BY 4.0", "geography":"India", "period":"2022-2023", "purpose":"Fatal scenario selection only"},
 "spt_chennai": {"source":"https://www.chennaitrafficdata.com/how-to-access", "doi":None, "license":"Access application required; redistribution not confirmed", "geography":"Chennai, India", "period":"Not verified", "purpose":"Future lateral behaviour calibration"},
 "kerala_police": {"source":"https://keralapolice.gov.in/crime/road-accidents", "doi":None, "license":"Public statistics; reuse terms not verified", "geography":"Kerala, India", "period":"Public reporting years", "purpose":"Regional evidence"},
 "freight_passenger_context": {"source":"https://www.data.gov.in/", "doi":None, "license":"Source-specific terms to verify", "geography":"India", "period":"Varies", "purpose":"Regional demand context"},
 "sumo_corridor": {"source":"Generated locally with Eclipse SUMO 1.29.0", "doi":None, "license":"Project-generated outputs", "geography":"Synthetic 3 km local corridor", "period":"Two 180-second demand scenarios", "purpose":"Infrastructure surrogate training and selection"},
}

FIELD_DEFINITIONS={
 "indian_highway":{"Accident_Severity_C":"Recorded crash severity: 1 fatal, 2 grievous, 3 minor, 4 no injury (inferred from casualty counts)",
   "Accident_Index":"Record identifier, excluded from predictors", "Date":"Excel date serial, unverified outliers present",
   "Time_of_Accident":"Local clock time", "Accident_Location_A_Chainage_km":"Highway chainage in km",
   "Number_of_Casualties_Fatel":"Fatal casualty count; post-crash outcome excluded from predictors",
   "Number_of_Casualties_GrievousInjury":"Grievously injured count; post-crash outcome excluded",
   "Number_of_Casualties_MinorInjury":"Minor injured count; post-crash outcome excluded"},
 "chennai_reconstructed":{"VehicleNumber":"Vehicle identifier within period", "VehicleType":"1 motorcycle, 2 car, 3 bus, 4 truck, 5 light commercial, 6 auto-rickshaw",
   "Time":"Seconds into observation period", "Length":"Vehicle length, m", "Width":"Vehicle width, m",
   "LongPosSCSB":"Longitudinal front position, m", "LongVelSCSB":"Longitudinal speed, m/s",
   "LongAccSCSB":"Longitudinal acceleration, m/s²", "LatPosSCSB":"Lateral center position, m",
   "LatVelSCSB":"Lateral velocity, m/s", "LatAccSCSB":"Lateral acceleration, m/s²",
   "Flag":"Manual correction indicator; nonzero rows excluded from microscopic analysis"},
 "stats19_2024":{"collision_index":"Shared collision identifier", "collision_severity":"Collision outcome; excluded from features",
   "casualty_severity":"Person outcome: 1 fatal, 2 serious, 3 slight", "vehicle_type":"Coded vehicle class; see DfT guide",
   "speed_limit":"Posted limit, mph", "number_of_vehicles":"Vehicles involved in collision"},
 "osm_corridor":{"elements":"OSM ways and nodes with tags and center coordinates; not a routable graph extract"},
 "sumo_corridor":{"intervention":"Executed SUMO network variant", "scenario":"Declared day or night freight demand assumption",
   "seed":"Reproducible SUMO random seed", "requested_trips":"Trips generated in route file",
   "completed_trips":"Trips arrived before the 540-second horizon", "vehicle_seconds":"Sum of vehicles active each simulation second",
   "severity_weighted_burden":"Sum of deduplicated SSM encounter urgency times consequence proxy",
   "weighted_burden_per_1000_vehicle_seconds":"Burden divided by exposure and multiplied by 1,000",
   "passenger_travel_time_s":"Mean completed non-freight trip duration, seconds",
   "freight_travel_time_s":"Mean completed truck and light commercial trip duration, seconds"},
}

LIMITATIONS={
 "indian_highway":["CSV has 3,253 rows versus 3,257 published observations", "Two corridors only", "Severity mapping inferred from casualty counts", "Date field has unverified outliers"],
 "chennai_original":["Publisher host timed out", "Publisher files are XLSX, not CSV"],
 "chennai_reconstructed":["Reconstructed data, not original raw trajectories", "Two adjacent afternoon periods only", "IDM fit failed held-out constant baseline"],
 "kerala_freight":["Public file metadata and SHA-256 visible, but direct download returned HTTP 403", "Hourly and origin-destination coverage unverified"],
 "morth_2024":["OpenCity direct CSV endpoint returned HTTP 403", "Aggregate counts cannot train an individual injury classifier"],
 "stats19_2024":["Great Britain only", "Police-reported injury collisions only; no property-damage-only outcomes"],
 "osm_corridor":["Small bounding box has local roads but no national highway", "Missing width, lane and speed attributes", "Not used as SUMO network"],
 "indian_fatal_media":["Public file metadata visible, but processed attributes were not downloadable", "Fatal-only media selection cannot estimate fatality probability"],
 "spt_chennai":["Data Application Form and researcher contact required; no public tabular file downloaded"],
 "kerala_police":["Public reports were not integrated into this prototype"],
 "freight_passenger_context":["No route-level hourly origin-destination observations acquired"],
 "sumo_corridor":["Synthetic traffic demand and idealized geometry", "SSM reported junction crossing geometry warnings", "Simulation outputs are not field-validated injury outcomes"],
}


def inspect_file(path: Path) -> dict:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        head = stream.read(512)
        if head.lstrip().lower().startswith((b"<!doctype html", b"<html")):
            raise ValueError("HTML response in place of a dataset")
        digest.update(head)
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    info = {"path":str(path.relative_to(root())), "size_bytes":path.stat().st_size,
            "sha256":digest.hexdigest(), "format":path.suffix.lower().lstrip("."),
            "rows":None, "columns":[], "missing_values":{}}
    if path.suffix.lower() == ".csv":
        total = 0
        missing = {}
        for chunk in pd.read_csv(path, chunksize=20000, low_memory=False, encoding_errors="replace"):
            total += len(chunk)
            for key, count in chunk.isna().sum().items():
                missing[key] = missing.get(key, 0) + int(count)
            if not info["columns"]:
                info["columns"] = list(chunk.columns)
        info["rows"] = total
        info["missing_values"] = missing
    elif path.suffix.lower()==".xlsx":
        from openpyxl import load_workbook
        workbook=load_workbook(path,read_only=True,data_only=True)
        rows=workbook.active.iter_rows(values_only=True)
        header=next(rows)
        info["columns"]=[str(h) for h in header]
        missing={key:0 for key in info["columns"]}
        count=0
        for row in rows:
            count+=1
            for key,value in zip(info["columns"],row):
                if value is None or value=="": missing[key]+=1
        info["rows"]=count
        info["missing_values"]=missing
    elif path.suffix.lower()==".json":
        data=json.loads(path.read_text())
        if isinstance(data,dict) and isinstance(data.get("elements"),list):
            info["rows"]=len(data["elements"])
            info["columns"]=["type","id","tags","center","nodes"]
    return info


def write_manifest(statuses: dict | None = None, used: set | None = None) -> list[dict]:
    statuses, used = statuses or {}, used or set()
    entries = []
    folders = {
      "indian_highway":"indian_highway_crashes", "chennai_original":"chennai_trajectories",
      "chennai_reconstructed":"chennai_trajectories",
      "kerala_freight":"kerala_freight", "morth_2024":"morth", "stats19_2024":"stats19",
      "osm_corridor":"osm", "indian_fatal_media":"indian_fatal_crashes",
      "spt_chennai":"spt", "kerala_police":"kerala_police",
      "freight_passenger_context":"freight_passenger_context", "sumo_corridor":"sumo_corridor",
    }
    for name, metadata in CATALOG.items():
        folder = location("results" if name=="sumo_corridor" else "data/raw/" + folders[name])
        files = [p for p in folder.iterdir() if p.is_file() and not p.is_symlink()] if folder.exists() else []
        if name=="chennai_original": files=[p for p in files if not p.name.startswith("reconstructed_")]
        if name=="chennai_reconstructed": files=[p for p in files if p.name.startswith("reconstructed_")]
        if name=="sumo_corridor": files=[p for p in files if p.name=="simulation_training_dataset.csv"]
        record = {"name":name, **metadata, "access_date":str(date.today()),
                  "status":statuses.get(name, "downloaded" if files else "pending"),
                  "used_in_training":name in used, "target_available":name in ("indian_highway","stats19_2024","sumo_corridor"),
                  "column_definitions":FIELD_DEFINITIONS.get(name,{}),
                  "units":"Publisher units; Chennai position m, speed m/s, acceleration m/s²",
                  "data_quality_limitations":LIMITATIONS.get(name,[]), "files":[]}
        for path in sorted(files):
            try:
                record["files"].append(inspect_file(path))
            except Exception as exc:
                record["files"].append({"path":str(path.relative_to(root())), "error":str(exc)})
                record["status"] = "quality_error"
        entries.append(record)
    location("results/data_manifest.json").write_text(json.dumps(entries,indent=2))
    with location("results/dataset_inventory.csv").open("w", newline="") as out:
        writer=csv.writer(out)
        writer.writerow(["dataset","status","file","bytes","rows","sha256","used_in_training"])
        for item in entries:
            for f in item["files"] or [{}]:
                writer.writerow([item["name"],item["status"],f.get("path",""),f.get("size_bytes",""),f.get("rows",""),f.get("sha256",""),item["used_in_training"]])
    lines=["# Dataset quality report", "", "Generated from files currently in the dedicated USB workspace.", ""]
    for item in entries:
        lines += [f"## {item['name']}", "", f"Status: {item['status']}. Licence: {item['license']}.",
                  f"Coverage: {item['geography']}; {item['period']}.", ""]
        for f in item["files"]:
            lines += [f"- {f.get('path')}: {f.get('rows','unknown')} rows; {f.get('size_bytes','unknown')} bytes; {len(f.get('columns',[]))} columns; {f.get('error','no file-level error')}."]
            if f.get("missing_values"):
                most=sorted(f["missing_values"].items(),key=lambda x:x[1],reverse=True)[:5]
                lines.append("- Most missing fields: "+", ".join(f"{key} {count}" for key,count in most)+".")
        for limitation in item["data_quality_limitations"]:
            lines.append("- Limitation: "+limitation+".")
        lines.append("")
    location("results/dataset_quality_report.md").write_text("\n".join(lines))
    return entries
