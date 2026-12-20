"""Checks the actual retained network and a fresh end-to-end SUMO execution."""
import json
import uuid
import xml.etree.ElementTree as ET

import pandas as pd

from roadshield.corridor import INTERVENTIONS, parse_ssm, network, routes, run_one
from roadshield.storage import location


def test_networks_are_distinct_and_left_hand():
    baseline = ET.parse(network("existing_damage")).getroot()
    widened = ET.parse(network("widened")).getroot()
    base_edges = {edge.get("id"): edge for edge in baseline.findall("edge")}
    wide_edges = {edge.get("id"): edge for edge in widened.findall("edge")}
    assert len(base_edges["ma"].findall("lane")) == 1
    assert len(wide_edges["ma"].findall("lane")) == 2
    assert INTERVENTIONS["targeted_speed_signal"]["approach_speed"] < INTERVENTIONS["resurfaced"]["approach_speed"]
    assert baseline.get("lefthand") == widened.get("lefthand") == "true"


def test_routes_are_reproducible_and_have_six_vehicle_types():
    first, classes = routes("day", 11)
    second, classes2 = routes("day", 11)
    assert first == second and classes == classes2
    assert len(classes) == 70
    root = ET.parse(first).getroot()
    assert {v.get("id") for v in root.findall("vType")} == {"motorcycle", "car", "truck", "bus", "auto", "lcv"}
    assert len(root.findall("vehicle")) == len(classes)


def test_ssm_reciprocal_deduplication_and_missing_values(tmp_path):
    xml = '''<SSMLog>
    <conflict begin="10" end="15" ego="a" foe="b"><minTTC type="1" value="1.5" speed="8"/></conflict>
    <conflict begin="11" end="16" ego="b" foe="a"><minTTC type="1" value="1.2" speed="9"/></conflict>
    <conflict begin="30" end="32" ego="a" foe="b"><PET type="10" value="1.0" speed="7"/></conflict>
    </SSMLog>'''
    path = tmp_path / "ssm.xml"
    path.write_text(xml)
    events = parse_ssm(path, "test", {"a": "motorcycle", "b": "car"})
    assert len(events) == 2
    assert events[0]["min_ttc_s"] == 1.2
    assert events[0]["min_pet_s"] is None
    assert events[1]["min_ttc_s"] is None
    assert events[1]["min_pet_s"] == 1.0
    assert events[0]["severity_weighted_score"] > 0


def test_exposure_and_optimization_validity():
    runs = pd.read_csv(location("results/corridor_comparison.csv"))
    assert len(runs) == 20
    assert (runs.status == "completed").all()
    assert (runs.completed_trips == runs.requested_trips).all()
    assert (runs.teleports == 0).all()
    assert (runs.vehicle_seconds > 0).all()
    assert (runs.weighted_burden_per_1000_vehicle_seconds >= 0).all()
    recommendations = json.loads(location("results/recommendations.json").read_text())
    assert len(recommendations) == 2
    assert all(r["status"] == "simulation_candidate_passed" for r in recommendations)
    assert all(r["candidate"] == "widened" for r in recommendations)


def test_actual_sumo_run():
    seed = 500_000 + uuid.uuid4().int % 400_000
    summary, events = run_one("existing_damage", "day", seed)
    assert summary["status"] == "completed"
    assert summary["requested_trips"] == summary["completed_trips"] == 70
    assert summary["teleports"] == 0
    assert summary["vehicle_seconds"] > 0
    assert isinstance(events, list)
