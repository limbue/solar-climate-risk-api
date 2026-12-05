import httpx
from fastapi import FastAPI, HTTPException, Query

NASA_POWER_URL = "https://power.larc.nasa.gov/api/temporal/climatology/point"

app = FastAPI(title="solar-climate-risk-api", version="0.1.0")


def fetch_annual_ghi(lat: float, lon: float) -> float:
    """Annual mean GHI in kWh/m^2/day from NASA POWER climatology."""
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
        value = float(resp.json()["properties"]["parameter"]["ALLSKY_SFC_SW_DWN"]["ANN"])
    except (httpx.HTTPError, KeyError, ValueError) as exc:
        raise HTTPException(status_code=502, detail="NASA POWER request failed") from exc
    if value < 0:  # NASA POWER uses -999 for missing data
        raise HTTPException(status_code=404, detail="No data for this location")
    return value


@app.get("/solar/site-assessment")
def site_assessment(
    lat: float = Query(..., ge=-90, le=90),
    lon: float = Query(..., ge=-180, le=180),
):
    ghi = fetch_annual_ghi(lat, lon)
    return {
        "latitude": lat,
        "longitude": lon,
        "annual_mean_ghi_kwh_m2_day": round(ghi, 2),
        "annual_ghi_kwh_m2_year": round(ghi * 365),
        "source": "NASA POWER climatology (ALLSKY_SFC_SW_DWN)",
    }
