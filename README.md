# Domestic & International Courier Backend

FastAPI backend for configurable courier/freight pricing.

## Features

- Actual weight calculation
- Volumetric weight calculation
- Chargeable weight = max(actual, volumetric)
- Domestic zone + weight-slab tariffs (source/destination cities are resolved to zones, no per-route entry required)
- International zone + service + weight tariffs (origin/destination countries are resolved to zones, no per-route entry required)
- Fuel and other configurable surcharges
- Customs clearance, duties/taxes and insurance inputs
- Tax calculation
- Calculation audit log
- SQLAlchemy
- SQLite for local development
- SQL Server supported through pyodbc

## Run

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/macOS:
# source .venv/bin/activate

pip install -r requirements.txt
copy .env.example .env
python seed.py
uvicorn app.main:app --reload
```

Swagger:
`http://127.0.0.1:8000/docs`

## SQL Server

Install Microsoft ODBC Driver 18 for SQL Server, then set DATABASE_URL in `.env`.

Example:

```text
mssql+pyodbc://USER:PASSWORD@SERVER/DATABASE?driver=ODBC+Driver+18+for+SQL+Server&TrustServerCertificate=yes
```

## Zone-based pricing (not route-based)

Pricing is no longer keyed by a specific source→destination "route" row.
Instead:

1. **Map each city/country to a zone, once**, via `POST /admin/city-zones`
   (domestic, e.g. `{"city": "Hyderabad", "zone": "South"}`) and
   `POST /admin/zones` (international, e.g. `{"country": "USA", "zone": "US"}`).
2. **Add tariffs keyed by zone-pair + weight slab**, via
   `POST /admin/domestic-rates` (`source_zone` / `destination_zone`) and
   `POST /admin/international-rates` (`origin_zone` / `destination_zone`).
3. At calculation time, `/calculate/domestic` and `/calculate/international`
   still accept plain `source_city`/`destination_city` or
   `origin_country`/`destination_country` names. The backend resolves each
   to its zone and matches the zone-pair tariff - so **any** source/destination
   combination built from mapped cities or countries is priced automatically,
   even if that exact pair was never entered as a route.

If a city or country hasn't been mapped to a zone yet, the calculator
returns a `422` telling you which one is missing - add it via the admin
endpoints above and the calculation will work immediately, for that city/
country and every future combination involving it.

## Important

The tariff values in `seed.py` are examples only. A production system must load your company's approved tariff tables, effective dates, fuel surcharge rules, tax rules, customs rules and service conditions.

The backend is intentionally tariff-driven instead of pretending there is one universal Navata formula.
