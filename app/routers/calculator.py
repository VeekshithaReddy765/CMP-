from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import CalculationLog
from app.schemas import (
    DomesticRequest,
    InternationalRequest,
    CalculationResponse,
    ChargeBreakdown,
)
from app.services.pricing import (
    package_weights,
    round_weight,
    calculate_distance_km,
    find_domestic_rate,
    find_international_rate,
    apply_surcharges,
)

router = APIRouter(tags=["Calculator"])


def money(value):
    return round(value, 2)


@router.post("/calculate/domestic", response_model=CalculationResponse)
def calculate_domestic(req: DomesticRequest, db: Session = Depends(get_db)):
    if not req.packages:
        raise HTTPException(status_code=422, detail="At least one package is required.")

    actual_weight, volumetric_weight = package_weights(req.packages)
    chargeable_weight = round_weight(max(actual_weight, volumetric_weight))

    try:
        distance = calculate_distance_km(req.source_city, req.destination_city)
    except LookupError as error:
        raise HTTPException(status_code=422, detail=str(error))

    article_type = req.packages[0].article_type or "general"

    rate = find_domestic_rate(
        db, distance, chargeable_weight, article_type
    )

    if not rate:
        raise HTTPException(
            status_code=404,
            detail=f"No domestic tariff found for {distance} km and {chargeable_weight} kg.",
        )

    base_freight = max(
        rate.minimum_charge,
        chargeable_weight * rate.rate_per_kg,
    )

    breakdown = [
        ChargeBreakdown(name="Base Freight", amount=money(base_freight))
    ]

    subtotal_before_surcharge = base_freight

    if req.door_delivery:
        breakdown.append(ChargeBreakdown(name="Door Delivery", amount=0))

    if req.special_handling > 0:
        subtotal_before_surcharge += req.special_handling
        breakdown.append(
            ChargeBreakdown(
                name="Special Handling",
                amount=money(req.special_handling),
            )
        )

    subtotal, surcharge_rows = apply_surcharges(
        db, subtotal_before_surcharge, False
    )

    for name, amount in surcharge_rows:
        breakdown.append(ChargeBreakdown(name=name, amount=amount))

    tax = money(subtotal * req.tax_rate / 100)
    total = money(subtotal + tax)

    breakdown.append(ChargeBreakdown(name="Tax", amount=tax))

    db.add(
        CalculationLog(
            shipment_type="domestic",
            source=req.source_city,
            destination=req.destination_city,
            distance_km=distance,
            chargeable_weight=chargeable_weight,
            subtotal=subtotal,
            tax=tax,
            total=total,
        )
    )
    db.commit()

    return CalculationResponse(
        shipment_type="domestic",
        source=req.source_city,
        destination=req.destination_city,
        distance_km=distance,
        actual_weight_kg=money(actual_weight),
        volumetric_weight_kg=money(volumetric_weight),
        chargeable_weight_kg=money(chargeable_weight),
        subtotal=money(subtotal),
        tax=tax,
        total=total,
        currency="INR",
        breakdown=breakdown,
    )


@router.post("/calculate/international", response_model=CalculationResponse)
def calculate_international(req: InternationalRequest, db: Session = Depends(get_db)):
    if not req.packages:
        raise HTTPException(status_code=422, detail="At least one package is required.")

    actual_weight, volumetric_weight = package_weights(req.packages)
    chargeable_weight = round_weight(max(actual_weight, volumetric_weight))

    try:
        distance = calculate_distance_km(
            req.origin_country,
            req.destination_country,
        )
    except LookupError as error:
        raise HTTPException(status_code=422, detail=str(error))

    rate = find_international_rate(
        db, distance, chargeable_weight, req.service_type
    )

    if not rate:
        raise HTTPException(
            status_code=404,
            detail=f"No international tariff found for {distance} km and {chargeable_weight} kg.",
        )

    base_freight = max(
        rate.minimum_charge,
        chargeable_weight * rate.rate_per_kg,
    )

    breakdown = [
        ChargeBreakdown(
            name="International Base Freight",
            amount=money(base_freight),
        )
    ]

    subtotal, surcharge_rows = apply_surcharges(
        db, base_freight, True
    )

    for name, amount in surcharge_rows:
        breakdown.append(ChargeBreakdown(name=name, amount=amount))

    if req.remote_area:
        subtotal += 500
        breakdown.append(
            ChargeBreakdown(name="Remote Area Surcharge", amount=500)
        )

    if req.customs_clearance > 0:
        subtotal += req.customs_clearance
        breakdown.append(
            ChargeBreakdown(
                name="Customs Clearance",
                amount=money(req.customs_clearance),
            )
        )

    if req.duties_taxes > 0:
        subtotal += req.duties_taxes
        breakdown.append(
            ChargeBreakdown(
                name="Duties & Taxes",
                amount=money(req.duties_taxes),
            )
        )

    if req.goods_value > 0 and req.insurance_rate > 0:
        insurance = req.goods_value * req.insurance_rate / 100
        subtotal += insurance
        breakdown.append(
            ChargeBreakdown(
                name="Insurance",
                amount=money(insurance),
            )
        )

    tax = money(subtotal * req.tax_rate / 100)
    total = money(subtotal + tax)

    breakdown.append(ChargeBreakdown(name="Tax", amount=tax))

    db.add(
        CalculationLog(
            shipment_type="international",
            source=req.origin_country,
            destination=req.destination_country,
            distance_km=distance,
            chargeable_weight=chargeable_weight,
            subtotal=subtotal,
            tax=tax,
            total=total,
        )
    )
    db.commit()

    return CalculationResponse(
        shipment_type="international",
        source=req.origin_country,
        destination=req.destination_country,
        distance_km=distance,
        actual_weight_kg=money(actual_weight),
        volumetric_weight_kg=money(volumetric_weight),
        chargeable_weight_kg=money(chargeable_weight),
        subtotal=money(subtotal),
        tax=tax,
        total=total,
        currency="INR",
        breakdown=breakdown,
    )
