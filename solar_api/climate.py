from typing import Dict

import httpx
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

NASA_POWER_URL = "https://power.larc.nasa.gov/api/temporal/climatology/point"
MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN",
          "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
PARAMS = ["T2M_MAX", "T2M_MIN", "PRECTOTCORR", "WS10M"]

router = APIRouter()


class Indicator(BaseModel):
    value: float
    unit: str
    level: str
    basis: str


class RiskSummary(BaseModel):
    latitude: float
    longitude: float
    heat: Indicator
    cold: Indicator
    dryness: Indicator
    wind: Indicator
    source: str
    methodology: str


def level_high(value: float, moderate: float, high: float) -> str:
    """Higher value = higher risk."""
    if value >= high:
        return "high"
    return "moderate" if value >= moderate else "low"


def level_low(value: float, moderate_below: float, high_below: float) -> str:
    """Lower value = higher risk."""
    if value < high_below:
        return "high"
    return "moderate" if value < moderate_below else "low"


def fetch_climatology(lat: float, lon: float) -> Dict[str, Dict[str, float]]:
    """Monthly and annual (ANN) climatology from NASA POWER for PARAMS."""
    params = {
        "parameters": ",".join(PARAMS),
        "community": "RE",
        "latitude": lat,
        "longitude": lon,
        "format": "JSON",
    }
    try:
        resp = httpx.get(NASA_POWER_URL, params=params, timeout=30)
        resp.raise_for_status()
        block = resp.json()["properties"]["parameter"]
        data = {p: {k: float(block[p][k]) for k in [*MONTHS, "ANN"]} for p in PARAMS}
    except (httpx.HTTPError, KeyError, ValueError) as exc:
        raise HTTPException(status_code=502, detail="NASA POWER request failed") from exc
    # NASA POWER uses -999 for missing data (temperatures can be negative, so test for it exactly)
    if any(v <= -900 for series in data.values() for v in series.values()):
        raise HTTPException(status_code=404, detail="No data for this location")
    return data


@router.get("/climate/risk-summary", response_model=RiskSummary)
def risk_summary(
    lat: float = Query(..., ge=-90, le=90),
    lon: float = Query(..., ge=-180, le=180),
):
    data = fetch_climatology(lat, lon)
    hottest = max(data["T2M_MAX"][m] for m in MONTHS)
    coldest = min(data["T2M_MIN"][m] for m in MONTHS)
    precip_year = data["PRECTOTCORR"]["ANN"] * 365
    wind = data["WS10M"]["ANN"]
    return RiskSummary(
        latitude=lat,
        longitude=lon,
        heat=Indicator(
            value=round(hottest, 1), unit="degC",
            level=level_high(hottest, 25, 30),
            basis="Mean daily max temperature of the hottest month",
        ),
        cold=Indicator(
            value=round(coldest, 1), unit="degC",
            level=level_low(coldest, 0, -10),
            basis="Mean daily min temperature of the coldest month",
        ),
        dryness=Indicator(
            value=round(precip_year), unit="mm/year",
            level=level_low(precip_year, 800, 400),
            basis="Annual precipitation (PRECTOTCORR)",
        ),
        wind=Indicator(
            value=round(wind, 1), unit="m/s",
            level=level_high(wind, 5, 8),
            basis="Annual mean wind speed at 10 m",
        ),
        source="NASA POWER climatology",
        methodology=(
            "Screening-level indicators from long-term climate averages. "
            "Thresholds are simple heuristics, not standards, and extreme events are not captured."
        ),
    )
