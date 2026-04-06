from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import date, datetime


# AQI category mapping
AQI_CATEGORY_MAP = [
    (50, "Good"),
    (100, "Satisfactory"),
    (200, "Moderate"),
    (300, "Poor"),
    (400, "Very Poor"),
    (500, "Severe"),
]


def aqi_to_category(aqi: int) -> str:
    """
    Convert AQI value to pollution category.
    """
    for limit, label in AQI_CATEGORY_MAP:
        if aqi <= limit:
            return label
    return "Severe"


# ----------------------------
# Create Record Schema
# ----------------------------
class RecordCreate(BaseModel):
    aqi: int = Field(..., ge=0, le=500)
    pollutant: str
    location: str
    date: date
    notes: Optional[str] = None

    @field_validator("location")
    @classmethod
    def validate_location(cls, v):
        if not v.strip():
            raise ValueError("Location cannot be empty")
        return v


# ----------------------------
# Update Record Schema
# ----------------------------
class RecordUpdate(BaseModel):
    aqi: Optional[int] = Field(None, ge=0, le=500)
    pollutant: Optional[str] = None
    location: Optional[str] = None
    date: Optional[date] = None
    notes: Optional[str] = None

    @field_validator("location")
    @classmethod
    def validate_location(cls, v):
        if v is not None and not v.strip():
            raise ValueError("Location cannot be empty")
        return v


# ----------------------------
# Response Schema
# ----------------------------
class RecordOut(BaseModel):
    id: int
    aqi: int
    pollutant: str
    location: str
    category: Optional[str]
    date: date
    notes: Optional[str]
    created_by: Optional[int]
    created_at: datetime

    class Config:
        from_attributes = True