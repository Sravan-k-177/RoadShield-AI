"""A 3 km left-hand SUMO corridor with four genuine alternatives and SSM events."""
import csv
import json
import math
import random
import subprocess
import time
import xml.etree.ElementTree as ET
from pathlib import Path

import traci

from .simulate import binary
from .storage import free_bytes, location

INTERVENTIONS={
 "existing_damage":{"surface_speed":8.0,"approach_speed":16.7,"approach_lanes":1,"junction":"priority","cost_tier":"existing","extra_width_m":0},
 "resurfaced":{"surface_speed":16.7,"approach_speed":16.7,"approach_lanes":1,"junction":"priority","cost_tier":"medium","extra_width_m":0},
 "widened":{"surface_speed":16.7,"approach_speed":16.7,"approach_lanes":2,"junction":"priority","cost_tier":"high","extra_width_m":3.2},
 "targeted_speed_signal":{"surface_speed":16.7,"approach_speed":10.0,"approach_lanes":1,"junction":"traffic_light","cost_tier":"medium","extra_width_m":0},
 "combined":{"surface_speed":16.7,"approach_speed":10.0,"approach_lanes":2,"junction":"traffic_light","cost_tier":"high","extra_width_m":3.2},
}
SCENARIOS={"day":{"main_gap_s":8.0,"branch_gap_s":15.0,"truck_share":0.10},
           "night_freight":{"main_gap_s":10.0,"branch_gap_s":15.0,"truck_share":0.35}}
TRIP_WINDOW_S=180
HORIZON_S=540
CLASS_FACTOR={"motorcycle":1.7,"car":1.0,"truck":1.4,"bus":1.3,"auto":1.25,"lcv":1.1}


def write_unique(path:Path, content:str):
    if path.exists(): return path
    with path.open("x") as out: out.write(content)
    return path


def network(intervention:str) -> Path:
    if intervention not in INTERVENTIONS: raise ValueError("Unknown intervention")
    d=INTERVENTIONS[intervention]
    prefix="simulation/experiments/corridor_"+intervention
    nodes=location(prefix+".nod.xml",True)
    edges=location(prefix+".edg.xml")
    net=location(prefix+".net.xml")
    if net.exists(): return net
    write_unique(nodes,'<nodes><node id="w" x="0" y="0"/><node id="m" x="700" y="0"/><node id="a" x="1300" y="0"/><node id="j" x="1600" y="0" type="'+d["junction"]+'"/><node id="e" x="3000" y="0"/><node id="v" x="1600" y="-400"/><node id="f" x="1600" y="400"/></nodes>')
    segments=[("wm","w","m",16.7,1),("mw","m","w",16.7,1),
      ("ma","m","a",d["surface_speed"],d["approach_lanes"]),("am","a","m",d["surface_speed"],d["approach_lanes"]),
      ("aj","a","j",d["approach_speed"],d["approach_lanes"]),("ja","j","a",d["approach_speed"],d["approach_lanes"]),
      ("je","j","e",16.7,1),("ej","e","j",16.7,1),
      ("vj","v","j",10,1),("jv","j","v",10,1),("fj","f","j",12,1),("jf","j","f",12,1)]
    write_unique(edges,"<edges>"+"".join(f'<edge id="{i}" from="{a}" to="{b}" speed="{speed}" numLanes="{lanes}" width="3.2"/>' for i,a,b,speed,lanes in segments)+"</edges>")
    process=subprocess.run([binary("netconvert"),"-n",str(nodes),"-e",str(edges),"-o",str(net),"--lefthand","--no-warnings"],capture_output=True,text=True,timeout=30)
    if process.returncode: raise RuntimeError(process.stderr[:1500])
    return net


def routes(scenario:str, seed:int) -> tuple[Path,dict]:
    if scenario not in SCENARIOS: raise ValueError("Unknown demand scenario")
    path=location(f"simulation/experiments/corridor_{scenario}_seed{seed}.rou.xml",True)
    map_path=location(f"simulation/experiments/corridor_{scenario}_seed{seed}_vehicle_classes.json")
    if path.exists() and map_path.exists(): return path,json.loads(map_path.read_text())
    rng=random.Random(seed)
    d=SCENARIOS[scenario]
    lines=['<routes>',
      '<vType id="motorcycle" vClass="motorcycle" carFollowModel="IDM" length="2" width="0.7" minGap="1" accel="1.75" decel="2" sigma="0.5" maxSpeed="20" maxSpeedLat="0.8" lcSublane="1"/>',
      '<vType id="car" vClass="passenger" carFollowModel="IDM" length="4.5" width="1.8" minGap="2" accel="1.4" decel="2" sigma="0.35" maxSpeed="20"/>',
      '<vType id="truck" vClass="truck" carFollowModel="IDM" length="10" width="2.5" minGap="2.5" accel="1.0" decel="1.6" sigma="0.3" maxSpeed="16"/>',
      '<vType id="bus" vClass="bus" carFollowModel="IDM" length="11" width="2.5" minGap="2.5" accel="1.0" decel="1.7" sigma="0.3" maxSpeed="16"/>',
      '<vType id="auto" vClass="passenger" carFollowModel="IDM" length="3" width="1.4" minGap="1.5" accel="1.4" decel="2" sigma="0.45" maxSpeed="16"/>',
      '<vType id="lcv" vClass="delivery" carFollowModel="IDM" length="5.5" width="2" minGap="2" accel="1.2" decel="1.8" sigma="0.35" maxSpeed="18"/>',
      '<route id="through_e" edges="wm ma aj je"/><route id="through_w" edges="ej ja am mw"/>',
      '<route id="village_e" edges="vj je"/><route id="freight_w" edges="fj ja am mw"/>',
      '<route id="through_f" edges="wm ma aj jf"/><route id="village_w" edges="vj ja am mw"/>']
    vehicle_rows=[]; classes={};number=0
    for route_list,gap in ((["through_e","through_w"],d["main_gap_s"]),
                           (["village_e","freight_w"],d["branch_gap_s"])):
        t=0.0
        while t<TRIP_WINDOW_S:
            for route in route_list:
                roll=rng.random()
                if roll<d["truck_share"]: klass="truck"
                elif roll<d["truck_share"]+0.22: klass="motorcycle"
                elif roll<d["truck_share"]+0.28: klass="auto"
                elif roll<d["truck_share"]+0.33: klass="lcv"
                elif roll<d["truck_share"]+0.36: klass="bus"
                else: klass="car"
                identifier=f"c{number}";number+=1;classes[identifier]=klass
                vehicle_rows.append((t,f'<vehicle id="{identifier}" type="{klass}" route="{route}" depart="{t:.1f}" departLane="best" departSpeed="0"/>'))
            t+=gap
    lines.extend(text for _,text in sorted(vehicle_rows,key=lambda x:x[0]))
    lines.append('</routes>')
    write_unique(path,"\n".join(lines))
    write_unique(map_path,json.dumps(classes,sort_keys=True))
    return path,classes


def valid_number(value):
    if value in (None,"NA","nan",""): return None
    try:
        number=float(value)
        return number if math.isfinite(number) else None
    except ValueError: return None


def parse_ssm(path:Path,run_id:str,classes:dict) -> list[dict]:
    raw=[]
    for _,element in ET.iterparse(path,events=("end",)):
        if element.tag!="conflict": continue
        first=element.attrib.get("ego");second=element.attrib.get("foe")
        if not first or not second or first==second: element.clear();continue
        ttc=element.find("minTTC");pet=element.find("PET");drac=element.find("maxDRAC")
        metric=ttc if ttc is not None else pet if pet is not None else drac
        codes=[int(item.get("type")) for item in (ttc,drac,pet) if item is not None and item.get("type","").isdigit()]
        code=111 if 111 in codes else codes[0] if codes else None
        kind=("simulated_collision" if code==111 else "following" if code in (1,2,3,18) else "merging" if code in (5,6,7,8,19)
              else "crossing" if code in (9,10,11,12,13,14,15,16,17) else "oncoming" if code==20 else "unknown")
        raw.append({"run_id":run_id,"pair":tuple(sorted((first,second))),
          "begin_s":valid_number(element.get("begin")),"end_s":valid_number(element.get("end")),
          "ego":first,"foe":second,"ego_class":classes.get(first),"foe_class":classes.get(second),
          "conflict_type":kind,"ssm_type_code":code,
          "min_ttc_s":valid_number(ttc.get("value")) if ttc is not None else None,
          "min_pet_s":valid_number(pet.get("value")) if pet is not None else None,
          "max_drac_mps2":valid_number(drac.get("value")) if drac is not None else None,
          "ego_speed_at_ttc_mps":valid_number(ttc.get("speed")) if ttc is not None else None,
          "ego_speed_at_event_mps":valid_number(metric.get("speed")) if metric is not None else None,
          "position":None if metric is None or metric.get("position")=="NA" else metric.get("position")})
        element.clear()
    # Reciprocal ego/foe reports of an overlapping encounter count once.
    raw.sort(key=lambda x:(x["pair"],x["begin_s"] or 0))
    merged=[]
    for event in raw:
        prior=merged[-1] if merged else None
        if prior and prior["pair"]==event["pair"] and event["begin_s"] is not None and prior["end_s"] is not None and event["begin_s"]<=prior["end_s"]+1:
            prior["end_s"]=max(prior["end_s"],event["end_s"] or prior["end_s"])
            if event["ssm_type_code"]==111:
                prior["ssm_type_code"]=111
                prior["conflict_type"]="simulated_collision"
            for key,choose in (("min_ttc_s",min),("min_pet_s",min),("max_drac_mps2",max)):
                values=[v for v in (prior[key],event[key]) if v is not None]
                prior[key]=choose(values) if values else None
        else: merged.append(event)
    for i,event in enumerate(merged):
        event["event_id"]=f"{run_id}_e{i}"
        event.pop("pair")
        ttc=event["min_ttc_s"];pet=event["min_pet_s"];drac=event["max_drac_mps2"]
        urgency=max((3-ttc)/3 if ttc is not None and ttc<3 else 0,
                    (2-pet)/2 if pet is not None and pet<2 else 0,
                    min(drac/6,1) if drac is not None and drac>3 else 0)
        consequence=max(CLASS_FACTOR.get(event["ego_class"],1),CLASS_FACTOR.get(event["foe_class"],1))
        speed=event["ego_speed_at_event_mps"]
        speed_factor=min(2.5,max(.5,(speed/10)**2)) if speed is not None else 1.0
        event["urgency"]=round(urgency,4)
        event["potential_consequence_factor"]=round(consequence*speed_factor,4)
        event["severity_weighted_score"]=round(urgency*consequence*speed_factor,4)
        event["higher_severity_potential"]=(urgency>=.7 and consequence>=1.3 and (speed is None or speed>=5))
    return merged


def run_one(intervention:str,scenario:str,seed:int, keep_trajectory=False) -> tuple[dict,list[dict]]:
    if free_bytes()<10*1024**3: raise RuntimeError("USB reserve reached")
    run_id=f"corridor_nosublane_{intervention}_{scenario}_{seed}"
    net=network(intervention);route,classes=routes(scenario,seed)
    ssm=location(f"simulation/conflicts/{run_id}.ssm.xml",True)
    if ssm.exists(): raise FileExistsError(ssm)
    fcd=location(f"simulation/trajectories/{run_id}.fcd.xml",True)
    command=[binary("sumo"),"-n",str(net),"-r",str(route),"--seed",str(seed),
      "--no-step-log","true","--duration-log.disable","true","--time-to-teleport","-1",
      "--device.ssm.probability","1",
      "--device.ssm.file",str(ssm),"--device.ssm.measures","TTC DRAC PET",
      "--device.ssm.thresholds","3 3 2","--device.ssm.trajectories","false",
      "--collision.action","warn","--no-warnings","true"]
    if keep_trajectory:command.extend(["--fcd-output",str(fcd)])
    started=time.monotonic();traci.start(command)
    departed={};arrived=0;teleports=0;travel={"passenger":[],"freight":[]}
    queue_seconds=0;vehicle_seconds=0;vehicle_km=0;hard_brakes=0;peak=0
    try:
        for step in range(HORIZON_S):
            traci.simulationStep()
            for vid in traci.simulation.getDepartedIDList():departed[vid]=step
            teleports+=traci.simulation.getStartingTeleportNumber()
            for vid in traci.simulation.getArrivedIDList():
                if vid in departed:
                    bucket="freight" if classes.get(vid) in ("truck","lcv") else "passenger"
                    travel[bucket].append(step-departed[vid]);arrived+=1
            active=traci.vehicle.getIDList();peak=max(peak,len(active));vehicle_seconds+=len(active)
            for vid in active:
                speed=traci.vehicle.getSpeed(vid)
                vehicle_km+=max(0,speed)/1000
                if speed<.5:queue_seconds+=1
                if traci.vehicle.getAcceleration(vid)<-3:hard_brakes+=1
            if step>TRIP_WINDOW_S and traci.simulation.getMinExpectedNumber()==0:break
    finally:traci.close()
    if not ssm.exists():raise RuntimeError("SSM file missing; conflict detection failed")
    events=parse_ssm(ssm,run_id,classes)
    requested=len(classes);departed_count=len(departed)
    summary={"run_id":run_id,"intervention":intervention,"scenario":scenario,"seed":seed,
      "network_length_m":3000,"lefthand":True,"requested_trips":requested,"departed_trips":departed_count,
      "undeparted_trips":requested-departed_count,"completed_trips":arrived,
      "unfinished_trips":departed_count-arrived,"completion_fraction":arrived/requested,
      "teleports":teleports,"vehicle_km":round(vehicle_km,3),"vehicle_seconds":vehicle_seconds,
      "conflict_events":len(events),"simulated_collisions":sum(e["conflict_type"]=="simulated_collision" for e in events),
      "higher_severity_conflicts":sum(e["higher_severity_potential"] for e in events),
      "severity_weighted_burden":round(sum(e["severity_weighted_score"] for e in events),4),
      "weighted_burden_per_1000_vehicle_seconds":round(1000*sum(e["severity_weighted_score"] for e in events)/vehicle_seconds,4) if vehicle_seconds else None,
      "higher_conflicts_per_1000_vehicle_seconds":round(1000*sum(e["higher_severity_potential"] for e in events)/vehicle_seconds,4) if vehicle_seconds else None,
      "hard_braking_events":hard_brakes,"queue_vehicle_seconds":queue_seconds,
      "passenger_travel_time_s":sum(travel["passenger"])/len(travel["passenger"]) if travel["passenger"] else None,
      "freight_travel_time_s":sum(travel["freight"])/len(travel["freight"]) if travel["freight"] else None,
      "peak_vehicles":peak,"runtime_s":round(time.monotonic()-started,3),"status":"completed",
      "cost_tier_assumption":INTERVENTIONS[intervention]["cost_tier"],
      "extra_width_m":INTERVENTIONS[intervention]["extra_width_m"]}
    return summary,events


def run_all():
    summaries=[];all_events=[]
    manifest=location("simulation/experiments/corridor_manifest.json",True)
    for intervention in INTERVENTIONS:
      for scenario in SCENARIOS:
       for seed in (11,29):
        try:
            summary,events=run_one(intervention,scenario,seed,
              keep_trajectory=intervention in ("existing_damage","targeted_speed_signal") and scenario=="day" and seed==11)
            all_events.extend(events)
        except Exception as exc:
            summary={"run_id":f"corridor_nosublane_{intervention}_{scenario}_{seed}","intervention":intervention,
                     "scenario":scenario,"seed":seed,"status":"failed","error":str(exc)}
        summaries.append(summary)
        manifest.write_text(json.dumps(summaries,indent=2))
    for relative,rows in (("results/corridor_comparison.csv",summaries),("results/corridor_conflicts.csv",all_events)):
        with location(relative,True).open("w",newline="") as out:
            fields=list(dict.fromkeys(key for row in rows for key in row))
            writer=csv.DictWriter(out,fieldnames=fields);writer.writeheader();writer.writerows(rows)
    location("results/corridor_run_summary.json").write_text(json.dumps(summaries,indent=2))
    return summaries


def reprocess_existing():
    """Recompute event classifications from immutable SSM logs without rerunning SUMO."""
    summaries=json.loads(location("results/corridor_run_summary.json").read_text())
    all_events=[]
    for summary in summaries:
        if summary["status"]!="completed":continue
        run_id=summary["run_id"]
        classes=json.loads(location(f"simulation/experiments/corridor_{summary['scenario']}_seed{summary['seed']}_vehicle_classes.json").read_text())
        events=parse_ssm(location(f"simulation/conflicts/{run_id}.ssm.xml"),run_id,classes)
        all_events.extend(events)
        burden=sum(e["severity_weighted_score"] for e in events)
        high=sum(e["higher_severity_potential"] for e in events)
        exposure=summary["vehicle_seconds"]
        summary.update(conflict_events=len(events),simulated_collisions=sum(e["conflict_type"]=="simulated_collision" for e in events),
          higher_severity_conflicts=high,severity_weighted_burden=round(burden,4),
          weighted_burden_per_1000_vehicle_seconds=round(1000*burden/exposure,4) if exposure else None,
          higher_conflicts_per_1000_vehicle_seconds=round(1000*high/exposure,4) if exposure else None)
    for relative,rows in (("results/corridor_comparison.csv",summaries),("results/corridor_conflicts.csv",all_events)):
        with location(relative,True).open("w",newline="") as out:
            fields=list(dict.fromkeys(key for row in rows for key in row))
            writer=csv.DictWriter(out,fieldnames=fields);writer.writeheader();writer.writerows(rows)
    location("results/corridor_run_summary.json").write_text(json.dumps(summaries,indent=2))
    return summaries,all_events


if __name__=="__main__":
    print(json.dumps(run_all()[-2:],indent=2))
