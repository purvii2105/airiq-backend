from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import Base, engine
from app.routes import auth_routes, record_routes, user_routes, dashboard_routes

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AIRIQ – Air Quality Data Management API",
    description="Backend for managing air quality records with RBAC and analytics.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_routes.router, prefix="/auth", tags=["Authentication"])
app.include_router(user_routes.router, prefix="/users", tags=["Users"])
app.include_router(record_routes.router, prefix="/records", tags=["Air Quality Records"])
app.include_router(dashboard_routes.router, prefix="/dashboard", tags=["Dashboard Analytics"])

@app.get("/")
def root():
    return {"message": "Welcome to AIRIQ API. Visit /docs for Swagger UI."}
