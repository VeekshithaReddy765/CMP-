from math import ceil, radians, sin, cos, sqrt, atan2
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models import DomesticRate, InternationalRate, Surcharge


# Coordinates are location data, not route records.
# For production, replace this dictionary with a geocoding API.
LOCATION_COORDINATES = {
    "hyderabad": (17.3850, 78.4867),
    "vijayawada": (16.5062, 80.6480),
    "chennai": (13.0827, 80.2707),
    "bengaluru": (12.9716, 77.5946),
    "mumbai": (19.0760, 72.8777),
    "pune": (18.5204, 73.8567),
    "delhi": (28.6139, 77.2090),
    "new delhi": (28.6139, 77.2090),
    "kolkata": (22.5726, 88.3639),
    "warangal": (17.9689, 79.5941),
    "tirupati": (13.6288, 79.4192),
    "visakhapatnam": (17.6868, 83.2185),
    "nagpur": (21.1458, 79.0882),
    "ahmedabad": (23.0225, 72.5714),
    "jaipur": (26.9124, 75.7873),
    "lucknow": (26.8467, 80.9462),
    "kochi": (9.9312, 76.2673),
    "coimbatore": (11.0168, 76.9558),
    "goa": (15.2993, 74.1240),

    "usa": (39.8283, -98.5795),
    "united states": (39.8283, -98.5795),
    "uk": (55.3781, -3.4360),
    "united kingdom": (55.3781, -3.4360),
    "canada": (56.1304, -106.3468),
    "india": (20.5937, 78.9629),
    "australia": (-25.2744, 133.7751),
    "germany": (51.1657, 10.4515),
    "france": (46.2276, 2.2137),
    "singapore": (1.3521, 103.8198),
    "uae": (23.4241, 53.8478),
    "united arab emirates": (23.4241, 53.8478),
}


def get_coordinates(location: str):
    key = location.strip().lower()
    coordinates = LOCATION_COORDINATES.get(key)
    if not coordinates:
        raise LookupError(
            f"Location '{location}' is not available. "
            "Add it to the geocoding provider or use a supported location."
        )
    return coordinates


def calculate_distance_km(source: str, destination: str) -> float:
    lat1, lon1 = get_coordinates(source)
    lat2, lon2 = get_coordinates(destination)

    earth_radius_km = 6371.0
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        sin(dlat / 2) ** 2
        + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    )
    c = 2 * atan2(sqrt(a), sqrt(1 - a))
    return round(earth_radius_km * c, 2)


def package_weights(packages):
    actual = 0.0
    volumetric = 0.0

    for package in packages:
        actual += package.quantity * package.weight_kg
        volumetric += package.quantity * (
            package.length_cm
            * package.width_cm
            * package.height_cm
            / 5000.0
        )

    return actual, volumetric


def round_weight(weight: float, increment: float = 0.5) -> float:
    return ceil(weight / increment) * increment


def find_domestic_rate(db: Session, distance_km, chargeable_weight, article_type):
    stmt = select(DomesticRate).where(
        DomesticRate.min_distance_km <= distance_km,
        DomesticRate.max_distance_km >= distance_km,
        DomesticRate.min_kg <= chargeable_weight,
        DomesticRate.max_kg >= chargeable_weight,
        DomesticRate.article_type.ilike(article_type),
        DomesticRate.active.is_(True),
    )
    return db.execute(stmt).scalars().first()


def find_international_rate(db: Session, distance_km, chargeable_weight, service_type):
    stmt = select(InternationalRate).where(
        InternationalRate.min_distance_km <= distance_km,
        InternationalRate.max_distance_km >= distance_km,
        InternationalRate.min_kg <= chargeable_weight,
        InternationalRate.max_kg >= chargeable_weight,
        InternationalRate.service_type.ilike(service_type),
        InternationalRate.active.is_(True),
    )
    return db.execute(stmt).scalars().first()


def apply_surcharges(db: Session, subtotal: float, international: bool):
    rows = db.execute(
        select(Surcharge).where(Surcharge.active.is_(True))
    ).scalars().all()

    total = subtotal
    result = []

    for surcharge in rows:
        if international and not surcharge.international:
            continue
        if not international and not surcharge.domestic:
            continue

        if surcharge.charge_type == "percentage":
            amount = subtotal * surcharge.value / 100
        else:
            amount = surcharge.value

        amount = round(amount, 2)
        total += amount
        result.append((surcharge.name, amount))

    return round(total, 2), result
