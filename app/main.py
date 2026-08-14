from fastapi import FastAPI
from app.database import Base, engine
from app.routers import calculator, admin

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Courier Pricing API",
    version="2.0.0",
    description="Distance, weight and dimension based courier pricing API",
)

app.include_router(calculator.router, prefix="/api/v1")
app.include_router(admin.router, prefix="/api/v1")


@app.get("/")
def root():
    return {
        "service": "courier-pricing-api",
        "status": "running",
    }


@app.get("/health")
def health():
    return {"status": "healthy"}
