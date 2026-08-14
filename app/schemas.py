from typing import List, Literal
from pydantic import BaseModel, Field


class Package(BaseModel):
    quantity: int = Field(1, ge=1)
    weight_kg: float = Field(..., gt=0)
    length_cm: float = Field(..., gt=0)
    width_cm: float = Field(..., gt=0)
    height_cm: float = Field(..., gt=0)
    article_type: str = "general"


class DomesticRequest(BaseModel):
    source_city: str
    destination_city: str
    packages: List[Package]
    goods_value: float = Field(0, ge=0)
    door_delivery: bool = False
    special_handling: float = Field(0, ge=0)
    tax_rate: float = Field(0, ge=0)


class InternationalRequest(BaseModel):
    origin_country: str
    destination_country: str
    service_type: Literal["economy", "express"] = "express"
    packages: List[Package]
    goods_value: float = Field(0, ge=0)
    remote_area: bool = False
    customs_clearance: float = Field(0, ge=0)
    duties_taxes: float = Field(0, ge=0)
    insurance_rate: float = Field(0, ge=0)
    tax_rate: float = Field(0, ge=0)


class ChargeBreakdown(BaseModel):
    name: str
    amount: float


class CalculationResponse(BaseModel):
    shipment_type: str
    source: str
    destination: str
    distance_km: float
    actual_weight_kg: float
    volumetric_weight_kg: float
    chargeable_weight_kg: float
    subtotal: float
    tax: float
    total: float
    currency: str
    breakdown: List[ChargeBreakdown]
