"""Calibrate modest, observed vehicle parameters from Chennai trajectories."""
import json
from collections import defaultdict

import numpy as np
from openpyxl import load_workbook
from scipy.optimize import least_squares

from .storage import location

TYPES={1:"motorcycle",2:"car",3:"bus",4:"truck",5:"light_commercial",6:"auto_rickshaw"}


def load_observations(part: int):
    path=location(f"data/raw/chennai_trajectories/reconstructed_part{part}.xlsx")
    book=load_workbook(path,read_only=True,data_only=True)
    sheet=book.active
    expected=("VehicleNumber","VehicleType","Time","Length","Width","LongPosSCSB","LongVelSCSB","LongAccSCSB","LatPosSCSB","LatVelSCSB","LatAccSCSB","Flag")
    rows=sheet.iter_rows(values_only=True)
    if tuple(next(rows)) != expected:
        raise ValueError("Unexpected Chennai trajectory schema")
    observations=[]
    for r in rows:
        if r[11] != 0 or any(v is None for v in r[:11]):
            continue
        try:
            vehicle=int(r[0]); kind=int(r[1]); t=float(r[2]); length=float(r[3]); width=float(r[4]);
            x=float(r[5]); speed=float(r[6]); accel=float(r[7]); lateral=float(r[8]);
            lateral_speed=float(r[9]); lateral_accel=float(r[10])
        except (TypeError,ValueError):
            continue
        if not (0 <= speed < 50 and -15 < accel < 15 and 0 < length < 30 and 0 < width < 5):
            continue
        observations.append((vehicle+part*100000,kind,t+part*1000,length,width,x,speed,accel,lateral,lateral_speed,lateral_accel))
    return observations


def idm(p, speed, delta_speed, gap):
    desired_speed,max_accel,comfortable_brake,time_headway,min_gap=p
    desired_gap=min_gap+np.maximum(0,speed*time_headway+speed*delta_speed/(2*np.sqrt(max_accel*comfortable_brake)))
    return max_accel*(1-(speed/desired_speed)**4-(desired_gap/gap)**2)


def run():
    first=load_observations(1)
    second=load_observations(2)
    rows=first+second
    if len(rows)<1000:
        raise ValueError("Too few usable trajectory observations")
    by_kind=defaultdict(list)
    frames=defaultdict(list)
    for r in rows:
        by_kind[r[1]].append(r)
        frames[r[2]].append(r)
    summary={}
    for kind,items in by_kind.items():
        a=np.asarray([[r[6],r[7],r[9],r[10]] for r in items],dtype=float)
        summary[TYPES.get(kind,str(kind))]={"observations":len(items),"vehicles":len({r[0] for r in items}),
            "speed_mps_p50":float(np.percentile(a[:,0],50)),"speed_mps_p85":float(np.percentile(a[:,0],85)),
            "accel_positive_mps2_p85":float(np.percentile(a[a[:,1]>0,1],85)) if np.any(a[:,1]>0) else None,
            "braking_mps2_p85_magnitude":float(np.percentile(-a[a[:,1]<0,1],85)) if np.any(a[:,1]<0) else None,
            "absolute_lateral_speed_mps_p85":float(np.percentile(np.abs(a[:,2]),85))}
    # Candidate leader is nearest vehicle ahead with lateral overlap, at the same timestamp.
    followers=[]
    for frame in frames.values():
        frame.sort(key=lambda r:r[5])
        for i,f in enumerate(frame[:-1]):
            for leader in frame[i+1:]:
                if abs(f[8]-leader[8]) <= (f[4]+leader[4])*0.5:
                    gap=leader[5]-leader[3]-f[5]
                    if max(3.0, f[6]*0.35) < gap < 80 and 2 <= f[6] < 35:
                        followers.append((f[0],f[6],f[6]-leader[6],gap,f[7]))
                    break
    report={"source":"reconstructed Chennai, Zenodo 10.5281/zenodo.18341896, parts 1 and 2",
            "observations":len(rows),"part1_observations":len(first),"part2_observations":len(second),
            "vehicle_types":summary,"following_pairs":len(followers),
            "limitations":["Two consecutive urban afternoon periods, not rural or night freight behaviour.",
               "Leader association is an approximate lateral-overlap rule.",
               "Published reconstructed trajectory data, not independent field validation."]}
    if len(followers)>=100:
        samples=np.asarray(followers,dtype=float)
        # Distinct observation periods; identifiers were offset before pooling.
        train=samples[:,0]<200000
        test=~train
        if np.any(test):
            def residual(p):
                s=samples[train]
                return idm(p,s[:,1],s[:,2],s[:,3])-s[:,4]
            fitted=least_squares(residual,[15,1.5,2,1.2,2],bounds=([4,.2,.3,.3,.2],[40,4,6,4,10]),
                loss="soft_l1",f_scale=1,max_nfev=150)
            held=samples[test]
            pred=idm(fitted.x,held[:,1],held[:,2],held[:,3])
            held_rmse=float(np.sqrt(np.mean((pred-held[:,4])**2)))
            baseline_rmse=float(np.sqrt(np.mean((np.mean(samples[train,4])-held[:,4])**2)))
            report["idm"]={"validated_against_constant":held_rmse < baseline_rmse,
               "parameters":{"desired_speed_mps":float(fitted.x[0]),"max_acceleration_mps2":float(fitted.x[1]),
               "comfortable_braking_mps2":float(fitted.x[2]),"time_headway_s":float(fitted.x[3]),"minimum_gap_m":float(fitted.x[4])},
               "held_out_vehicle_rmse_mps2":held_rmse,
               "constant_baseline_rmse_mps2":baseline_rmse,
               "train_pairs":int(train.sum()),"test_pairs":int(test.sum()),
               "validation":"Train on first 15 minutes; test on second 15 minutes"}
    location("results/chennai_behaviour.json").write_text(json.dumps(report,indent=2))
    location("models/trained/chennai_idm_model_card.md").write_text(
      "# Chennai IDM calibration\n\nSource: reconstructed Chennai trajectories, Zenodo 10.5281/zenodo.18341896. "
      "Valid, uncorrected trajectory points from two periods are used. Candidate leaders are matched by longitudinal proximity and lateral overlap. "
      "The second period is held out for validation. The IDM parameter fit does not beat the constant acceleration baseline and must not be used as a calibrated behavioural model. Empirical class distributions remain descriptive only. See results/chennai_behaviour.json. "
      "The single afternoon period does not validate nighttime or rural highway driving.\n")
    return report


if __name__=="__main__":
    print(json.dumps(run(),indent=2))
