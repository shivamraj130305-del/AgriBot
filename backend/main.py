"""
AgriBot FastAPI Application
Central Agro-Decision Support Backend implementing the hybrid architecture.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load root .env file
root_env = Path(__file__).resolve().parent.parent / ".env"
if root_env.exists():
    load_dotenv(dotenv_path=root_env)

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List

from backend.services.weather import fetch_weather_data
from backend.services.agronomy import evaluate_agro_advisory, CROPS_DATABASE
from backend.services.groq_ai import ask_agribot_assistant
from backend.services.crop_recommender import predict_crop
from backend.services.history import (
    save_advisory_history,
    get_advisory_history,
    save_contact_message
)

app = FastAPI(
    title="AgriBot Agro-Decision Support System",
    description="Precision Agricultural Advisory Engine combining meteorological intelligence and Groq LLaMA 3.3.",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class AdvisoryRequest(BaseModel):
    crop: str = Field(default="Rice", description="Target crop name")
    stage: str = Field(default="Tillering", description="Crop growth stage")
    soil_type: str = Field(default="Clay Loam", description="Field soil texture")
    city: str = Field(default="Vinukonda", description="Farmer district or location")
    user_email: Optional[str] = Field(default="guest_farmer", description="Authenticated farmer email")


class ChatRequest(BaseModel):
    prompt: str = Field(..., description="Farmer question")
    city: Optional[str] = Field(default="Vinukonda", description="Location context")
    crop: Optional[str] = Field(default="Rice", description="Current crop context")
    groq_key: Optional[str] = Field(default=None, description="Optional custom Groq API key")
    advisory: Optional[Dict[str, Any]] = Field(default=None, description="Active advisory state")


class ContactRequest(BaseModel):
    name: str
    email: str
    phone: Optional[str] = ""
    message: str


class CropRecommendationRequest(BaseModel):
    N: Optional[float] = Field(default=None, ge=0, le=300, description="Nitrogen content in soil (kg/ha)")
    P: Optional[float] = Field(default=None, ge=0, le=300, description="Phosphorus content in soil (kg/ha)")
    K: Optional[float] = Field(default=None, ge=0, le=300, description="Potassium content in soil (kg/ha)")
    nitrogen: Optional[float] = Field(default=None, ge=0, le=300, description="Nitrogen content alias")
    phosphorus: Optional[float] = Field(default=None, ge=0, le=300, description="Phosphorus content alias")
    potassium: Optional[float] = Field(default=None, ge=0, le=300, description="Potassium content alias")
    temperature: float = Field(..., ge=-10, le=60, description="Ambient temperature in °C")
    humidity: float = Field(..., ge=0, le=100, description="Relative humidity in %")
    ph: float = Field(..., ge=0, le=14, description="Soil pH value (0-14)")
    rainfall: float = Field(..., ge=0, le=1000, description="Rainfall in mm")


@app.get("/api/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "AgriBot Agro-DSS Engine",
        "version": "2.1.0",
        "ml_crop_recommendation_loaded": True,
        "crops_supported": list(CROPS_DATABASE.keys()),
        "groq_configured": bool(os.getenv("GROQ_KEY")),
        "owm_configured": bool(os.getenv("OWM_KEY")),
        "supabase_configured": bool(os.getenv("SUPABASE_URL"))
    }


@app.post("/api/recommend-crop")
async def recommend_crop_endpoint(req: CropRecommendationRequest):
    """
    ML-Powered Crop Recommendation Endpoint.
    Accepts 7 soil and climate parameters: N, P, K, temperature, humidity, pH, rainfall.
    Uses trained Random Forest Classifier to predict the optimal crop.
    """
    n_val = req.N if req.N is not None else req.nitrogen
    p_val = req.P if req.P is not None else req.phosphorus
    k_val = req.K if req.K is not None else req.potassium

    if n_val is None or p_val is None or k_val is None:
        raise HTTPException(
            status_code=422,
            detail="Missing required nutrient parameters: N, P, and K are required."
        )

    try:
        result = predict_crop(
            N=n_val,
            P=p_val,
            K=k_val,
            temperature=req.temperature,
            humidity=req.humidity,
            ph=req.ph,
            rainfall=req.rainfall
        )
        return result
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Crop recommendation prediction failed: {str(e)}"
        )


@app.get("/api/weather")
async def get_weather(city: str = Query(default="Vinukonda", description="City or district name")):
    try:
        data = await fetch_weather_data(city)
        return data
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch weather: {str(e)}")


@app.post("/api/advisory")
async def generate_advisory(req: AdvisoryRequest):
    try:
        weather_data = await fetch_weather_data(req.city)
        current = weather_data.get("current", {})
        raw_forecast = weather_data.get("raw_forecast", [])

        # Evaluate deterministic agronomic rules
        advisory_result = evaluate_agro_advisory(
            crop_name=req.crop,
            stage=req.stage,
            soil_type=req.soil_type,
            weather_summary=current,
            forecast_list=raw_forecast
        )

        advisory_result["location"] = req.city
        advisory_result["weather_current"] = current
        advisory_result["daily_forecast"] = weather_data.get("daily_forecast", [])

        # Persist advisory history
        await save_advisory_history(
            user_email=req.user_email,
            crop=req.crop,
            location=req.city,
            advisory_data=advisory_result
        )

        return advisory_result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Advisory generation failed: {str(e)}")


@app.post("/api/chat")
async def chat_with_agribot(req: ChatRequest):
    try:
        weather_summary = f"Location: {req.city}. "
        try:
            w = await fetch_weather_data(req.city)
            curr = w.get("current", {})
            weather_summary += (
                f"Temp: {curr.get('temp')}°C, Humidity: {curr.get('humidity')}%, "
                f"Wind: {curr.get('wind_speed')} km/h, Condition: {curr.get('description')}."
            )
        except Exception:
            pass

        answer = await ask_agribot_assistant(
            prompt=req.prompt,
            weather_context=weather_summary,
            advisory_context=req.advisory,
            custom_groq_key=req.groq_key
        )
        return {"answer": answer}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chat failed: {str(e)}")


@app.get("/api/advisory/history")
async def list_advisory_history(user_email: Optional[str] = None):
    try:
        history = await get_advisory_history(user_email)
        return {"history": history}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch history: {str(e)}")


@app.post("/api/contact")
async def submit_contact(req: ContactRequest):
    try:
        result = await save_contact_message(
            name=req.name,
            email=req.email,
            phone=req.phone,
            message=req.message
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to record contact: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("FASTAPI_PORT", "8000"))
    uvicorn.run("backend.main:app", host="0.0.0.0", port=port, reload=True)
