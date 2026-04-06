"""
seed.py – Populates the DB with:
  • 3 default users  (admin / analyst / viewer)
  • 20 sample air quality records derived from your knowledge base cities
Run once: python seed.py
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from datetime import date, timedelta
import random

from app.database import SessionLocal, engine, Base
from app.models.user import User
from app.models.record import AirQualityRecord
from app.utils.auth import hash_password
from app.schemas.record_schema import aqi_to_category

Base.metadata.create_all(bind=engine)
db = SessionLocal()

# ── Users ──────────────────────────────────────────────────────────────────────
USERS = [
    {"name": "Admin User",   "email": "admin@airiq.com",   "password": "Admin@123",   "role": "admin"},
    {"name": "Riya Analyst", "email": "analyst@airiq.com", "password": "Analyst@123", "role": "analyst"},
    {"name": "Sam Viewer",   "email": "viewer@airiq.com",  "password": "Viewer@123",  "role": "viewer"},
]

for u in USERS:
    if not db.query(User).filter(User.email == u["email"]).first():
        db.add(User(
            name=u["name"], email=u["email"],
            password_hash=hash_password(u["password"]),
            role=u["role"], status="active"
        ))
db.commit()
admin_user = db.query(User).filter(User.role == "admin").first()

# ── Air Quality Records ────────────────────────────────────────────────────────
CITIES     = ["Bengaluru", "Delhi", "Mumbai", "Chennai", "Kolkata", "Hyderabad", "Pune", "Ahmedabad"]
POLLUTANTS = ["PM2.5", "PM10", "NO2", "SO2", "CO", "O3"]
BASE_DATE  = date(2024, 1, 1)

if db.query(AirQualityRecord).count() == 0:
    for i in range(40):
        aqi  = random.randint(20, 480)
        rec  = AirQualityRecord(
            aqi        = aqi,
            pollutant  = random.choice(POLLUTANTS),
            location   = random.choice(CITIES),
            category   = aqi_to_category(aqi),
            date       = BASE_DATE + timedelta(days=i * 3),
            notes      = f"Sample record #{i+1}",
            created_by = admin_user.id,
        )
        db.add(rec)
    db.commit()

db.close()
print("✅ Database seeded successfully!")
print("\nLogin credentials:")
for u in USERS:
    print(f"  {u['role']:8s}  {u['email']}  /  {u['password']}")
