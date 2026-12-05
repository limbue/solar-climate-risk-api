from typing import Dict, Optional

import httpx
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel

from solar_api.climate import router as climate_router

NASA_POWER_URL = "https://power.larc.nasa.gov/api/temporal/climatology/point"
MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN",
          "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
DAYS_IN_MONTH = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]

app = FastAPI(title="solar-climate-risk-api", version="0.3.0")
app.include_router(climate_router)


class EnergyEstimate(BaseModel):
    kwp: float
    performance_ratio: float
    annual_kwh: int
    monthly_kwh: Dict[str, int]
    assumptions: str


class SiteAssessment(BaseModel):
    latitude: float
    longitude: float
    annual_mean_ghi_kwh_m2_day: float
    annual_ghi_kwh_m2_year: int
    monthly_mean_ghi_kwh_m2_day: Dict[str, float]
    energy_estimate: Optional[EnergyEstimate] = None
    source: str


def fetch_ghi_climatology(lat: float, lon: float) -> Dict[str, float]:
    """Monthly and annual (ANN) mean GHI in kWh/m^2/day from NASA POWER climatology."""
    params = {
        "parameters": "ALLSKY_SFC_SW_DWN",
        "community": "RE",
        "latitude": lat,
        "longitude": lon,
        "format": "JSON",
    }
    try:
        resp = httpx.get(NASA_POWER_URL, params=params, timeout=30)
        resp.raise_for_status()
        values = resp.json()["properties"]["parameter"]["ALLSKY_SFC_SW_DWN"]
        result = {key: float(values[key]) for key in [*MONTHS, "ANN"]}
    except (httpx.HTTPError, KeyError, ValueError) as exc:
        raise HTTPException(status_code=502, detail="NASA POWER request failed") from exc
    if any(v < 0 for v in result.values()):  # NASA POWER uses -999 for missing data
        raise HTTPException(status_code=404, detail="No data for this location")
    return result


def estimate_energy(ghi: Dict[str, float], kwp: float, pr: float) -> EnergyEstimate:
    """Rough PV yield: kWp x GHI (kWh/m^2/day) x days x PR, on a horizontal plane."""
    monthly = {
        m: kwp * pr * ghi[m] * days for m, days in zip(MONTHS, DAYS_IN_MONTH)
    }
    return EnergyEstimate(
        kwp=kwp,
        performance_ratio=pr,
        annual_kwh=round(sum(monthly.values())),
        monthly_kwh={m: round(v) for m, v in monthly.items()},
        assumptions=(
            "Horizontal-plane irradiance (no tilt/orientation), "
            "flat performance ratio, no shading or degradation."
        ),
    )


@app.get("/solar/site-assessment", response_model=SiteAssessment)
def site_assessment(
    lat: float = Query(..., ge=-90, le=90),
    lon: float = Query(..., ge=-180, le=180),
    kwp: Optional[float] = Query(None, gt=0, le=10000, description="Installed PV capacity in kWp"),
    performance_ratio: float = Query(0.75, gt=0, le=1, description="System performance ratio"),
):
    ghi = fetch_ghi_climatology(lat, lon)
    return SiteAssessment(
        latitude=lat,
        longitude=lon,
        annual_mean_ghi_kwh_m2_day=round(ghi["ANN"], 2),
        annual_ghi_kwh_m2_year=round(ghi["ANN"] * 365),
        monthly_mean_ghi_kwh_m2_day={m: round(ghi[m], 2) for m in MONTHS},
        energy_estimate=estimate_energy(ghi, kwp, performance_ratio) if kwp else None,
        source="NASA POWER climatology (ALLSKY_SFC_SW_DWN)",
    )
