from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date

from app.database import get_db
from app.models.record import AirQualityRecord
from app.models.user import User
from app.schemas.record_schema import RecordCreate, RecordUpdate, RecordOut, aqi_to_category
from app.middleware.role_guard import require_any, require_analyst_or_admin, require_admin

router = APIRouter()


# ---------------------------------------------------
# LIST RECORDS (Filtering + Pagination)
# ---------------------------------------------------
@router.get("/", response_model=List[RecordOut])
def list_records(
    location: Optional[str] = Query(None),
    pollutant: Optional[str] = Query(None),
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    _: User = Depends(require_any),
):
    query = db.query(AirQualityRecord).filter(AirQualityRecord.is_deleted == False)

    # Filtering
    if location:
        query = query.filter(AirQualityRecord.location.ilike(f"%{location}%"))

    if pollutant:
        query = query.filter(AirQualityRecord.pollutant.ilike(f"%{pollutant}%"))

    if start_date:
        query = query.filter(AirQualityRecord.date >= start_date)

    if end_date:
        query = query.filter(AirQualityRecord.date <= end_date)

    # Pagination
    offset = (page - 1) * limit

    records = query.offset(offset).limit(limit).all()

    return records


# ---------------------------------------------------
# GET SINGLE RECORD
# ---------------------------------------------------
@router.get("/{record_id}", response_model=RecordOut)
def get_record(
    record_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_any)
):
    record = db.query(AirQualityRecord).filter(
        AirQualityRecord.id == record_id,
        AirQualityRecord.is_deleted == False
    ).first()

    if not record:
        raise HTTPException(status_code=404, detail="Record not found")

    return record


# ---------------------------------------------------
# CREATE RECORD
# ---------------------------------------------------
@router.post("/", response_model=RecordOut, status_code=status.HTTP_201_CREATED)
def create_record(
    payload: RecordCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_analyst_or_admin),
):
    record = AirQualityRecord(
        **payload.model_dump(),
        category=aqi_to_category(payload.aqi),
        created_by=current_user.id,
    )

    db.add(record)
    db.commit()
    db.refresh(record)

    return record


# ---------------------------------------------------
# UPDATE RECORD
# ---------------------------------------------------
@router.put("/{record_id}", response_model=RecordOut)
def update_record(
    record_id: int,
    payload: RecordUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_analyst_or_admin),
):
    record = db.query(AirQualityRecord).filter(
        AirQualityRecord.id == record_id,
        AirQualityRecord.is_deleted == False
    ).first()

    if not record:
        raise HTTPException(status_code=404, detail="Record not found")

    updates = payload.model_dump(exclude_none=True)

    for field, value in updates.items():
        setattr(record, field, value)

    # Recalculate category if AQI changes
    if "aqi" in updates:
        record.category = aqi_to_category(record.aqi)

    db.commit()
    db.refresh(record)

    return record


# ---------------------------------------------------
# DELETE RECORD (SOFT DELETE)
# ---------------------------------------------------
@router.delete("/{record_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_record(
    record_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    record = db.query(AirQualityRecord).filter(
        AirQualityRecord.id == record_id,
        AirQualityRecord.is_deleted == False
    ).first()

    if not record:
        raise HTTPException(status_code=404, detail="Record not found")

    # Soft delete
    record.is_deleted = True

    db.commit()