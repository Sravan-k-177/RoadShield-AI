from backend import fastapi_app as api


def test_api_result_envelopes_and_validation():
    assert api.health()["schema_version"] == "1.0"
    rows = api.comparison()["data"]
    assert len(rows) == 10
    assert api.validation()["data"]["experiment_runs"] == 20
    assert len(api.recommendations()["data"]) == 2
    assert len(api.datasets()["data"]) >= 8
    explain = api.explain()["data"]
    assert "mean_absolute_contribution" in explain and len(explain["mean_absolute_contribution"]) >= 4
    assert api.SimulationRequest(intervention="widened", scenario="day", seed=2027).seed == 2027
