from backend.app.routes.analysis import router as analysis_router
from backend.app.routes.historical import router as historical_router
from backend.app.routes.cities import router as cities_router
from backend.app.routes.pollutants import router as pollutants_router
from backend.app.routes.stations import router as stations_router
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="AQI360 API",
    description="Air Quality Monitoring and Analytics API",
    version="1.0.0"
)

app.include_router(analysis_router)
app.include_router(historical_router)
app.include_router(cities_router)
app.include_router(pollutants_router)
app.include_router(stations_router)

# Frontend connection
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {
        "message": "Welcome to AQI360 API",
        "status": "Running"
    }


@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "project": "AQI360",
        "database": "PostgreSQL"
    }
