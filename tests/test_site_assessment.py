from fastapi.testclient import TestClient

from solar_api import main

client = TestClient(main.app)


def fake_climatology(lat, lon):
    data = {m: 3.0 for m in main.MONTHS}
    data["JUN"] = 5.5
    data["DEC"] = 0.5
    data["ANN"] = 3.0
    return data


def test_site_assessment(monkeypatch):
    monkeypatch.setattr(main, "fetch_ghi_climatology", fake_climatology)
    r = client.get("/solar/site-assessment", params={"lat": 52.52, "lon": 13.405})
    assert r.status_code == 200
    body = r.json()
    assert body["annual_mean_ghi_kwh_m2_day"] == 3.0
    assert body["annual_ghi_kwh_m2_year"] == 1095
    assert len(body["monthly_mean_ghi_kwh_m2_day"]) == 12
    assert body["monthly_mean_ghi_kwh_m2_day"]["JUN"] == 5.5
    assert body["monthly_mean_ghi_kwh_m2_day"]["DEC"] == 0.5
    assert body["energy_estimate"] is None


def test_energy_estimate(monkeypatch):
    monkeypatch.setattr(main, "fetch_ghi_climatology", fake_climatology)
    r = client.get(
        "/solar/site-assessment",
        params={"lat": 52.52, "lon": 13.405, "kwp": 5, "performance_ratio": 0.8},
    )
    assert r.status_code == 200
    est = r.json()["energy_estimate"]
    assert est["monthly_kwh"]["JAN"] == 372   # 5 * 0.8 * 3.0 * 31
    assert est["monthly_kwh"]["JUN"] == 660   # 5 * 0.8 * 5.5 * 30
    assert est["monthly_kwh"]["DEC"] == 62    # 5 * 0.8 * 0.5 * 31
    assert est["annual_kwh"] == 4370


def test_invalid_latitude():
    r = client.get("/solar/site-assessment", params={"lat": 100, "lon": 0})
    assert r.status_code == 422


def test_invalid_kwp():
    r = client.get("/solar/site-assessment", params={"lat": 52.5, "lon": 13.4, "kwp": -1})
    assert r.status_code == 422
