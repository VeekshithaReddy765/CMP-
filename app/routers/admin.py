from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.database import get_db
from app.models import DomesticRate, InternationalRate, Surcharge, TaxRate

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.post("/domestic-rates")
def create_domestic_rate(rate: dict, db: Session = Depends(get_db)):
    obj = DomesticRate(**rate)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.get("/domestic-rates")
def list_domestic_rates(db: Session = Depends(get_db)):
    return db.execute(select(DomesticRate)).scalars().all()


@router.post("/international-rates")
def create_international_rate(rate: dict, db: Session = Depends(get_db)):
    obj = InternationalRate(**rate)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.get("/international-rates")
def list_international_rates(db: Session = Depends(get_db)):
    return db.execute(select(InternationalRate)).scalars().all()


@router.post("/surcharges")
def create_surcharge(surcharge: dict, db: Session = Depends(get_db)):
    obj = Surcharge(**surcharge)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.get("/surcharges")
def list_surcharges(db: Session = Depends(get_db)):
    return db.execute(select(Surcharge)).scalars().all()


@router.post("/tax-rates")
def create_tax_rate(tax: dict, db: Session = Depends(get_db)):
    obj = TaxRate(**tax)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.get("/tax-rates")
def list_tax_rates(db: Session = Depends(get_db)):
    return db.execute(select(TaxRate)).scalars().all()
