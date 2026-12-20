import json
import pandas as pd

from roadshield.storage import location
from roadshield.train_crash import FEATURES, load


def test_crash_target_and_leakage_exclusions():
    data,target,boundary=load()
    assert len(data)==3253 and 1000<boundary<2000
    assert set(target.unique())=={0,1}
    assert not any("Casualt" in name or "Severity" in name for name in FEATURES)


def test_experiment_groups_and_verification():
    runs=pd.read_csv(location("simulation/experiments/results.csv"))
    assert len(runs)==32 and (runs.status=="completed").all()
    assert (runs.completed_trips<=runs.requested_trips).all()
    optimized=json.loads(location("results/optimization.json").read_text())
    assert len(optimized["scenarios"])==4
    assert all(len(s.get("verification",[]))==2 for s in optimized["scenarios"] if s["status"]=="verified_simulation_constraints")
