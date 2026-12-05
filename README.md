# solar-climate-risk-api
Solar site assessment and climate risk screening from NASA POWER climatology (DWD open data support planned).

## Quick start
```bash
pip install -r requirements.txt
uvicorn solar_api.main:app --reload
curl "http://127.0.0.1:8000/solar/site-assessment?lat=52.52&lon=13.405&kwp=5"
curl "http://127.0.0.1:8000/climate/risk-summary?lat=52.52&lon=13.405"
```

Interactive docs: http://127.0.0.1:8000/docs

## Endpoints

### GET /solar/site-assessment
| Parameter | Required | Description |
|---|---|---|
| `lat`, `lon` | yes | Site coordinates (degrees) |
| `kwp` | no | Installed PV capacity in kWp; adds an energy estimate |
| `performance_ratio` | no | System performance ratio, default 0.75 |

Example (Berlin, 5 kWp):
```json
{
  "latitude": 52.52,
  "longitude": 13.405,
  "annual_mean_ghi_kwh_m2_day": 2.83,
  "annual_ghi_kwh_m2_year": 1034,
  "monthly_mean_ghi_kwh_m2_day": {
    "JAN": 0.64,
    "FEB": 1.35,
    "MAR": 2.44,
    "APR": 4.04,
    "MAY": 4.88,
    "JUN": 5.28,
    "JUL": 4.94,
    "AUG": 4.24,
    "SEP": 3.1,
    "OCT": 1.72,
    "NOV": 0.79,
    "DEC": 0.48
  },
  "energy_estimate": {
    "kwp": 5.0,
    "performance_ratio": 0.75,
    "annual_kwh": 3877,
    "monthly_kwh": {
      "JAN": 75,
      "FEB": 141,
      "MAR": 284,
      "APR": 454,
      "MAY": 567,
      "JUN": 595,
      "JUL": 575,
      "AUG": 493,
      "SEP": 349,
      "OCT": 199,
      "NOV": 89,
      "DEC": 56
    },
    "assumptions": "Horizontal-plane irradiance (no tilt/orientation), flat performance ratio, no shading or degradation."
  },
  "source": "NASA POWER climatology (ALLSKY_SFC_SW_DWN)"
}
```

Monthly energy = `kWp x PR x mean GHI (kWh/m2/day) x days in month`. It uses
horizontal-plane irradiance (no tilt or orientation) and ignores shading and degradation.

### GET /climate/risk-summary
Screening indicators (heat, cold, dryness, wind) from long-term climate averages.
Thresholds are simple heuristics, not standards, and extreme events are not captured.

Example (Berlin):
```json
{
  "latitude": 52.52,
  "longitude": 13.405,
  "heat": {
    "value": 37.7,
    "unit": "degC",
    "level": "high",
    "basis": "Mean daily max temperature of the hottest month"
  },
  "cold": {
    "value": -23.9,
    "unit": "degC",
    "level": "high",
    "basis": "Mean daily min temperature of the coldest month"
  },
  "dryness": {
    "value": 602.0,
    "unit": "mm/year",
    "level": "moderate",
    "basis": "Annual precipitation (PRECTOTCORR)"
  },
  "wind": {
    "value": 4.5,
    "unit": "m/s",
    "level": "low",
    "basis": "Annual mean wind speed at 10 m"
  },
  "source": "NASA POWER climatology",
  "methodology": "Screening-level indicators from long-term climate averages. Thresholds are simple heuristics, not standards, and extreme events are not captured."
}
```

## Architecture

Current:
```text
NASA POWER climatology --> FastAPI endpoints --> JSON (OpenAPI docs)
```

Planned:
```text
NASA POWER climatology --+
                         +--> shared core library --> FastAPI endpoints
DWD Open Data (CDC)   ---+
```

## Roadmap
- [x] `/solar/site-assessment`: annual and monthly GHI, kWp-based energy estimate
- [x] `/climate/risk-summary`: heat, cold, dryness, wind indicators
- [ ] DWD station fetcher and `/dwd/anomaly`
- [ ] Risk summary v2: variability and extreme-event indicators
- [ ] PyPI package and Docker image

## Contributing
Bug reports and dataset suggestions are welcome. See the open issues for current
priorities, or open an issue before sending a pull request.

## Data sources
NASA POWER (climatology); DWD Open Data (planned)

## License
MIT
