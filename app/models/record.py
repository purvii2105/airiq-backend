from sqlalchemy import Column, Integer, String, Date, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base

class AirQualityRecord(Base):
    __tablename__ = "records"

    id = Column(Integer, primary_key=True, index=True)
    aqi = Column(Integer, nullable=False)
    pollutant = Column(String, nullable=False)
    location = Column(String, nullable=False)
    category = Column(String)
    date = Column(Date)
    notes = Column(String)

    created_by = Column(Integer, ForeignKey("users.id"))

    creator = relationship("User")