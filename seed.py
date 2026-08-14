from app.database import Base, engine, SessionLocal
from app.models import DomesticRate, InternationalRate, Surcharge

Base.metadata.create_all(bind=engine)
db = SessionLocal()

# Demo distance/weight tariffs.
# Replace these with your approved commercial tariffs.

domestic_rates = [
    DomesticRate(min_distance_km=0, max_distance_km=100,
                 min_kg=0.1, max_kg=25, article_type="general",
                 rate_per_kg=10, minimum_charge=50),

    DomesticRate(min_distance_km=100.01, max_distance_km=300,
                 min_kg=0.1, max_kg=25, article_type="general",
                 rate_per_kg=15, minimum_charge=75),

    DomesticRate(min_distance_km=300.01, max_distance_km=600,
                 min_kg=0.1, max_kg=25, article_type="general",
                 rate_per_kg=20, minimum_charge=100),

    DomesticRate(min_distance_km=600.01, max_distance_km=1000,
                 min_kg=0.1, max_kg=25, article_type="general",
                 rate_per_kg=25, minimum_charge=125),

    DomesticRate(min_distance_km=1000.01, max_distance_km=2000,
                 min_kg=0.1, max_kg=25, article_type="general",
                 rate_per_kg=30, minimum_charge=150),

    DomesticRate(min_distance_km=2000.01, max_distance_km=10000,
                 min_kg=0.1, max_kg=25, article_type="general",
                 rate_per_kg=35, minimum_charge=175),

    # Higher weight slab
    DomesticRate(min_distance_km=0, max_distance_km=10000,
                 min_kg=25.01, max_kg=50, article_type="general",
                 rate_per_kg=18, minimum_charge=450),

    DomesticRate(min_distance_km=0, max_distance_km=10000,
                 min_kg=50.01, max_kg=100, article_type="general",
                 rate_per_kg=16, minimum_charge=800),
]

international_rates = [
    InternationalRate(min_distance_km=0, max_distance_km=5000,
                       min_kg=0.1, max_kg=5, service_type="express",
                       rate_per_kg=1200, minimum_charge=1200),

    InternationalRate(min_distance_km=5000.01, max_distance_km=10000,
                       min_kg=0.1, max_kg=5, service_type="express",
                       rate_per_kg=1500, minimum_charge=1500),

    InternationalRate(min_distance_km=10000.01, max_distance_km=20000,
                       min_kg=0.1, max_kg=5, service_type="express",
                       rate_per_kg=1800, minimum_charge=1800),

    InternationalRate(min_distance_km=0, max_distance_km=20000,
                       min_kg=5.01, max_kg=20, service_type="express",
                       rate_per_kg=1300, minimum_charge=6500),
]

for obj in domestic_rates:
    db.add(obj)

for obj in international_rates:
    db.add(obj)

if not db.query(Surcharge).filter(
    Surcharge.name == "Fuel Surcharge"
).first():
    db.add(
        Surcharge(
            name="Fuel Surcharge",
            domestic=True,
            international=True,
            charge_type="percentage",
            value=5,
            active=True,
        )
    )

db.commit()
db.close()

print("Database seeded with distance-based courier tariffs.")
