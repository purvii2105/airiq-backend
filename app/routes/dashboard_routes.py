from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.analytics_service import (
    average_aqi,
    pollutant_distribution,
    location_summary,
    monthly_trend,
    category_distribution
)

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/average-aqi")
def average_aqi_api(db: Session = Depends(get_db)):
    return {"average_aqi": average_aqi(db)}


@router.get("/pollutant-distribution")
def pollutant_distribution_api(db: Session = Depends(get_db)):
    return pollutant_distribution(db)


@router.get("/location-summary")
def location_summary_api(db: Session = Depends(get_db)):
    return location_summary(db)


@router.get("/monthly-trend")
def monthly_trend_api(db: Session = Depends(get_db)):
    return monthly_trend(db)


@router.get("/category-distribution")
def category_distribution_api(db: Session = Depends(get_db)):
    return category_distribution(db)