# Distance-Based Courier Backend

This version removes city-to-city and country-to-country route pricing.

Pricing flow:

Source + Destination
-> coordinates
-> Haversine distance
-> chargeable weight
-> distance/weight tariff
-> surcharge
-> tax
-> final amount

The server port is unchanged: 8000.

## Run

Activate the virtual environment:

PowerShell:
.venv\Scripts\activate

If your database is an old version of this project, delete the old SQLite database first.
Then seed:

python seed.py

Start:

uvicorn app.main:app --reload

Swagger:

http://127.0.0.1:8000/docs

## Important

The included tariffs are demo values only. Replace them with your approved commercial tariffs.

The coordinate dictionary is a simple local geocoding substitute so the project can run without an external API key. For production, replace `LOCATION_COORDINATES` in `app/services/pricing.py` with a real geocoding provider and use road distance if required by the commercial pricing model.

No route table is used. Adding a new route is not necessary.
