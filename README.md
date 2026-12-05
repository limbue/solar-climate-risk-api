# solar-climate-risk-api
Solar site assessment and climate risk summaries from NASA POWER and DWD open data.

## Quick start
```bash
pip install -r requirements.txt
uvicorn solar_api.main:app --reload
curl "http://127.0.0.1:8000/solar/site-assessment?lat=52.52&lon=13.405"
```

Example response (Berlin):
```json
{"latitude":52.52,"longitude":13.405,"annual_mean_ghi_kwh_m2_day":2.83,"annual_ghi_kwh_m2_year":1034,"source":"NASA POWER climatology (ALLSKY_SFC_SW_DWN)"}
```

## Endpoints
- `GET /solar/site-assessment?lat=&lon=` (available)
- `/climate/risk-summary` (planned)
- `/dwd/anomaly` (planned)

## Data sources
NASA POWER, DWD Open Data

## License
MIT
