from fastapi.testclient import TestClient

from solar_api import main

client = TestClient(main.app)


def test_site_assessment(monkeypatch):
    monkeypatch.setattr(main, "fetch_annual_ghi", lambda lat, lon: 3.0)
    r = client.get("/solar/site-assessment", params={"lat": 52.52, "lon": 13.405})
    assert r.status_code == 200
    body = r.json()
    assert body["annual_mean_ghi_kwh_m2_day"] == 3.0
    assert body["annual_ghi_kwh_m2_year"] == 1095


def test_invalid_latitude():
    r = client.get("/solar/site-assessment", params={"lat": 100, "lon": 0})
    assert r.status_code == 422
