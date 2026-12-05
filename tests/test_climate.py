from fastapi.testclient import TestClient

from solar_api import climate, main

client = TestClient(main.app)


def flat(value):
    d = {m: value for m in climate.MONTHS}
    d["ANN"] = value
    return d


def fake_climatology(lat, lon):
    t_max = flat(20.0)
    t_max["JUL"] = 32.0
    t_min = flat(5.0)
    t_min["JAN"] = -12.0
    return {
        "T2M_MAX": t_max,
        "T2M_MIN": t_min,
        "PRECTOTCORR": flat(1.0),
        "WS10M": flat(6.0),
    }


def test_risk_summary(monkeypatch):
    monkeypatch.setattr(climate, "fetch_climatology", fake_climatology)
    r = client.get("/climate/risk-summary", params={"lat": 52.52, "lon": 13.405})
    assert r.status_code == 200
    body = r.json()
    assert body["heat"]["value"] == 32.0 and body["heat"]["level"] == "high"
    assert body["cold"]["value"] == -12.0 and body["cold"]["level"] == "high"
    assert body["dryness"]["value"] == 365 and body["dryness"]["level"] == "high"
    assert body["wind"]["value"] == 6.0 and body["wind"]["level"] == "moderate"


def test_levels():
    assert climate.level_high(24.9, 25, 30) == "low"
    assert climate.level_high(25, 25, 30) == "moderate"
    assert climate.level_low(0, 0, -10) == "low"
    assert climate.level_low(-0.1, 0, -10) == "moderate"


def test_invalid_longitude():
    r = client.get("/climate/risk-summary", params={"lat": 0, "lon": 200})
    assert r.status_code == 422
