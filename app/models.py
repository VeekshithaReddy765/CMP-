from datetime import datetime
from sqlalchemy import String, Integer, Float, Boolean, DateTime
from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base


class DomesticRate(Base):
    __tablename__ = "domestic_rates"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    min_distance_km: Mapped[float] = mapped_column(Float)
    max_distance_km: Mapped[float] = mapped_column(Float)
    min_kg: Mapped[float] = mapped_column(Float)
    max_kg: Mapped[float] = mapped_column(Float)
    article_type: Mapped[str] = mapped_column(String(50), default="general")
    rate_per_kg: Mapped[float] = mapped_column(Float)
    minimum_charge: Mapped[float] = mapped_column(Float, default=0)
    active: Mapped[bool] = mapped_column(Boolean, default=True)


class InternationalRate(Base):
    __tablename__ = "international_rates"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    min_distance_km: Mapped[float] = mapped_column(Float)
    max_distance_km: Mapped[float] = mapped_column(Float)
    min_kg: Mapped[float] = mapped_column(Float)
    max_kg: Mapped[float] = mapped_column(Float)
    service_type: Mapped[str] = mapped_column(String(50), default="express")
    rate_per_kg: Mapped[float] = mapped_column(Float)
    minimum_charge: Mapped[float] = mapped_column(Float, default=0)
    active: Mapped[bool] = mapped_column(Boolean, default=True)


class Surcharge(Base):
    __tablename__ = "surcharges"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)
    domestic: Mapped[bool] = mapped_column(Boolean, default=True)
    international: Mapped[bool] = mapped_column(Boolean, default=True)
    charge_type: Mapped[str] = mapped_column(String(20))
    value: Mapped[float] = mapped_column(Float)
    active: Mapped[bool] = mapped_column(Boolean, default=True)


class TaxRate(Base):
    __tablename__ = "tax_rates"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)
    rate: Mapped[float] = mapped_column(Float)
    active: Mapped[bool] = mapped_column(Boolean, default=True)


class CalculationLog(Base):
    __tablename__ = "calculation_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    shipment_type: Mapped[str] = mapped_column(String(30))
    source: Mapped[str] = mapped_column(String(100))
    destination: Mapped[str] = mapped_column(String(100))
    distance_km: Mapped[float] = mapped_column(Float)
    chargeable_weight: Mapped[float] = mapped_column(Float)
    subtotal: Mapped[float] = mapped_column(Float)
    tax: Mapped[float] = mapped_column(Float)
    total: Mapped[float] = mapped_column(Float)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
