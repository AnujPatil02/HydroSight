import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.routers import forecast, generation, optimization, risk, aqualens, groundwater

app = FastAPI(
    title="HydroSight API",
    description="Integrated Reservoir Intelligence & Hydropower Optimization",
    version="1.0.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], allow_methods=["*"], allow_headers=["*"],
)
app.include_router(forecast,     prefix="/forecast",    tags=["Water Forecasting"])
app.include_router(generation,   prefix="/generation",  tags=["Generation"])
app.include_router(optimization, prefix="/release",     tags=["Optimization"])
app.include_router(risk,         prefix="/alerts",      tags=["Risk"])
app.include_router(aqualens,     prefix="/corporate",   tags=["AquaLens"])
app.include_router(groundwater,  prefix="/groundwater", tags=["Groundwater"])

@app.get("/")
def root():
    return {"status": "ok", "project": "HydroSight", "version": "1.0.0"}

@app.get("/health")
def health():
    return {"status": "healthy"}