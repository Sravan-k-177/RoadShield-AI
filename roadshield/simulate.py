"""Small SUMO intersection experiments; observed measures are simulation proxies."""
import csv
import json
import os
import random
import subprocess
import shutil
from pathlib import Path
from xml.sax.saxutils import escape

import numpy as np
import traci

from .storage import free_bytes, location

NODES="""<nodes><node id="w" x="0" y="100"/><node id="e" x="400" y="100"/><node id="s" x="200" y="0"/><node id="n" x="200" y="200"/><node id="j" x="200" y="100" type="{junction}"/></nodes>"""
EDGES="""<edges><edge id="wj" from="w" to="j" numLanes="1" speed="20"/><edge id="je" from="j" to="e" numLanes="1" speed="20"/><edge id="ej" from="e" to="j" numLanes="1" speed="20"/><edge id="jw" from="j" to="w" numLanes="1" speed="20"/><edge id="sj" from="s" to="j" numLanes="1" speed="15"/><edge id="jn" from="j" to="n" numLanes="1" speed="15"/><edge id="nj" from="n" to="j" numLanes="1" speed="15"/><edge id="js" from="j" to="s" numLanes="1" speed="15"/></edges>"""

CONFIG=json.loads((Path(__file__).resolve().parent.parent/"configs/scenarios.json").read_text())


def binary(name: str) -> str:
    local=Path(__file__).resolve().parent.parent/".venv/bin"/name
    found=str(local) if local.exists() else shutil.which(name)
    if not found: raise RuntimeError(f"SUMO executable missing: {name}")
    return found


def networks():
    for signal in (0,1):
        prefix=f"simulation/experiments/net_{signal}"
        net=location(prefix+".net.xml",True)
        if net.exists():
            continue
        nodes=location(prefix+".nod.xml");edges=location(prefix+".edg.xml")
        nodes.write_text(NODES.format(junction="traffic_light" if signal else "priority"))
        edges.write_text(EDGES)
        result=subprocess.run([binary("netconvert"),
           "-n",str(nodes),"-e",str(edges),"-o",str(net),"--no-warnings"],
           capture_output=True,text=True,timeout=30)
        if result.returncode:
            raise RuntimeError(result.stderr[:1000])


def route_file(design: dict, seed: int, path: Path):
    randomizer=random.Random(seed)
    # Traffic volumes and truck mix are declared assumptions, pending local counts.
    periods={period:(CONFIG[f"{period}_main_road_arrival_gap_seconds"],
                     CONFIG[f"{period}_side_road_arrival_gap_seconds"]) for period in ("day","night")}
    main_gap,side_gap=periods[design["demand"]]
    lines=['<routes>', '<vType id="car" vClass="passenger" accel="1.4" decel="2.0" sigma="0.4" length="4.5" minGap="2"/>',
           '<vType id="truck" vClass="truck" accel="1.0" decel="1.6" sigma="0.3" length="10" minGap="2.5"/>',
           '<vType id="motorcycle" vClass="motorcycle" accel="1.7" decel="2.0" sigma="0.5" length="2" minGap="1"/>',
           '<route id="we" edges="wj je"/><route id="ew" edges="ej jw"/>',
           '<route id="sn" edges="sj jn"/><route id="ns" edges="nj js"/>']
    count=0
    vehicles=[]
    for routes,gap in ((["we","ew"],main_gap),(["sn","ns"],side_gap)):
        t=0.0
        while t<CONFIG["observation_window_seconds"]:
            for route in routes:
                klass="truck" if randomizer.random()<design["truck_share"] else ("motorcycle" if randomizer.random()<0.25 else "car")
                vehicles.append((t,f'<vehicle id="v{count}" type="{klass}" route="{route}" depart="{t:.1f}" departLane="best" departSpeed="0"/>'))
                count+=1
            t+=gap
    lines.extend(vehicle for _,vehicle in sorted(vehicles,key=lambda x:x[0]))
    lines.append('</routes>')
    path.write_text("\n".join(lines))
    return count


def run_one(design: dict, seed: int) -> dict:
    if free_bytes()<10*1024**3:
        raise RuntimeError("USB free-space buffer reached")
    networks()
    identifier=f"s{design['signal']}_v{design['speed_mps']}_t{design['truck_share']}_d{design['demand']}_r{seed}"
    route=location("simulation/experiments/"+identifier+".rou.xml",True)
    if route.exists():
        raise FileExistsError(route)
    requested=route_file(design,seed,route)
    net=location(f"simulation/experiments/net_{design['signal']}.net.xml")
    traci.start([binary("sumo"),"-n",str(net),
        "-r",str(route),"--seed",str(seed),"--no-step-log","true","--duration-log.disable","true",
        "--waiting-time-memory","1000"],port=None)
    departed={}; observed_types={}; travel={"passenger":[],"freight":[]}
    burden=0.0; higher=0; brakes=0; queue=0.0; exposure=0; finished=0
    try:
        for step in range(CONFIG["simulation_horizon_seconds"]):
            traci.simulationStep()
            for vehicle in traci.simulation.getDepartedIDList():
                departed[vehicle]=step
                observed_types[vehicle]=traci.vehicle.getTypeID(vehicle)
                traci.vehicle.setMaxSpeed(vehicle,float(design["speed_mps"]))
            for vehicle in traci.simulation.getArrivedIDList():
                if vehicle in departed:
                    group="freight" if observed_types[vehicle]=="truck" else "passenger"
                    travel[group].append(step-departed[vehicle])
                    finished+=1
            current=traci.vehicle.getIDList()
            exposure+=len(current)
            for vehicle in current:
                try:
                    speed=traci.vehicle.getSpeed(vehicle)
                    if speed<0.5: queue+=1
                    if traci.vehicle.getAcceleration(vehicle)<-3: brakes+=1
                    lead=traci.vehicle.getLeader(vehicle,50)
                    if lead:
                        relative=speed-traci.vehicle.getSpeed(lead[0])
                        if relative>0.1 and lead[1]>0:
                            ttc=lead[1]/relative
                            if ttc<2:
                                weight=3 if observed_types.get(vehicle)=="truck" else 1
                                burden+=weight*(2-ttc)
                                if ttc<1: higher+=1
                except traci.TraCIException:
                    continue
            if step>CONFIG["observation_window_seconds"] and traci.simulation.getMinExpectedNumber()==0:
                break
    finally:
        traci.close()
    return {"id":identifier,**design,"seed":seed,"requested_trips":requested,
      "completed_trips":finished,"vehicle_seconds_exposure":exposure,
      "severity_weighted_conflict_proxy":round(burden,4),
      "higher_severity_conflict_proxy":higher,"hard_braking_events":brakes,
      "queue_vehicle_seconds":round(queue,2),
      "passenger_travel_time_s":float(np.mean(travel["passenger"])) if travel["passenger"] else None,
      "freight_travel_time_s":float(np.mean(travel["freight"])) if travel["freight"] else None,
      "status":"completed"}


def run_experiments():
    results=[]
    # 16 distinct designs, two independent traffic seeds. Small enough for a hackathon laptop.
    for signal in range(len(CONFIG["junction_options"])):
      for speed in CONFIG["speed_cap_mps_options"]:
       for truck in CONFIG["truck_share_options"]:
        for demand in ("day","night"):
         design={"signal":signal,"speed_mps":speed,"truck_share":truck,"demand":demand}
         for seed in (11,29):
          try: item=run_one(design,seed)
          except Exception as exc: item={"id":f"{signal}_{speed}_{truck}_{demand}_{seed}",**design,"seed":seed,"status":"failed","error":str(exc)}
          results.append(item)
          location("simulation/experiments/manifest.json").write_text(json.dumps(results,indent=2))
    with location("simulation/experiments/results.csv").open("w",newline="") as out:
        keys=list(dict.fromkeys(k for row in results for k in row))
        writer=csv.DictWriter(out,fieldnames=keys);writer.writeheader();writer.writerows(results)
    return results


if __name__=="__main__":
    print(json.dumps(run_experiments()[-2:],indent=2))
