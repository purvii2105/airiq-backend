from sqlalchemy.orm import Session
from sqlalchemy import func
from collections import defaultdict
from app.models.record import AirQualityRecord


# ---------------------------------------------------
# Average AQI
# ---------------------------------------------------
def average_aqi(db: Session) -> float:
    records = db.query(AirQualityRecord).filter(
        AirQualityRecord.is_deleted == False
    ).all()

    if not records:
        return 0.0

    avg = sum(r.aqi for r in records) / len(records)

    return round(avg, 2)


# ---------------------------------------------------
# Pollutant Distribution
# ---------------------------------------------------
def pollutant_distribution(db: Session) -> dict:
    rows = (
        db.query(AirQualityRecord.pollutant, func.count(AirQualityRecord.id))
        .filter(AirQualityRecord.is_deleted == False)
        .group_by(AirQualityRecord.pollutant)
        .all()
    )

    return {pollutant: count for pollutant, count in rows}


# ---------------------------------------------------
# Location AQI Summary
# ---------------------------------------------------
def location_summary(db: Session) -> dict:
    rows = (
        db.query(AirQualityRecord.location, func.avg(AirQualityRecord.aqi))
        .filter(AirQualityRecord.is_deleted == False)
        .group_by(AirQualityRecord.location)
        .all()
    )

    return {loc: round(avg, 2) for loc, avg in rows}


# ---------------------------------------------------
# Monthly AQI Trend
# ---------------------------------------------------
def monthly_trend(db: Session) -> dict:
    records = db.query(AirQualityRecord).filter(
        AirQualityRecord.is_deleted == False
    ).all()

    month_data = defaultdict(list)

    for r in records:
        month = r.date.strftime("%b")
        month_data[month].append(r.aqi)

    return {
        month: round(sum(values) / len(values), 2)
        for month, values in month_data.items()
    }


# ---------------------------------------------------
# Category Distribution
# ---------------------------------------------------
def category_distribution(db: Session) -> dict:
    rows = (
        db.query(AirQualityRecord.category, func.count(AirQualityRecord.id))
        .filter(AirQualityRecord.is_deleted == False)
        .group_by(AirQualityRecord.category)
        .all()
    )

    return {category: count for category, count in rows}