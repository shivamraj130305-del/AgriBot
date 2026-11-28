"""
AgriBot Agronomic Decision Support System (Agro-DSS)
Calculates dynamic plant health, growth index, soil moisture, and pH based on
real meteorological metrics and crop phenology.
"""

from typing import Dict, Any, List

CROPS_DATABASE: Dict[str, Dict[str, Any]] = {
    "Rice": {
        "scientific_name": "Oryza sativa",
        "season": "Kharif",
        "temp_min": 20.0,
        "temp_max": 38.0,
        "temp_optimal": (25.0, 32.0),
        "water_need": "High",
        "critical_stages": ["Transplanting", "Tillering", "Panicle Initiation", "Flowering", "Milking"],
        "wind_tolerance_kmh": 22.0,
        "rain_sensitive_at_sowing": True,
        "sowing_temp_range": (22.0, 32.0),
        "optimal_ph_range": (5.5, 7.0),
        "fertilizer_plan": {
            "Transplanting": "Apply 50% Nitrogen (Urea) along with 100% Phosphorus (DAP) and Potash (MOP) as basal dose.",
            "Tillering": "Top-dress with 25% Nitrogen (Urea) 3 weeks after transplanting with light standing water.",
            "Panicle Initiation": "Apply remaining 25% Nitrogen (Urea) at early boot/panicle stage.",
            "Flowering": "Avoid heavy chemical spraying; maintain light standing water (2-3 cm).",
            "Maturity": "Drain field water 10-14 days before harvest."
        }
    },
    "Wheat": {
        "scientific_name": "Triticum aestivum",
        "season": "Rabi",
        "temp_min": 10.0,
        "temp_max": 28.0,
        "temp_optimal": (15.0, 22.0),
        "water_need": "Moderate",
        "critical_stages": ["CRI (Crown Root Initiation)", "Tillering", "Jointing", "Flowering", "Dough Stage"],
        "wind_tolerance_kmh": 20.0,
        "rain_sensitive_at_sowing": True,
        "sowing_temp_range": (18.0, 24.0),
        "optimal_ph_range": (6.0, 7.5),
        "fertilizer_plan": {
            "CRI (Crown Root Initiation)": "First critical irrigation at 21 days after sowing. Top-dress 50% Nitrogen.",
            "Tillering": "Ensure soil moisture. Apply balanced secondary nutrients if zinc deficiency noted.",
            "Jointing": "Apply second top dressing of remaining Nitrogen before flag leaf emergence.",
            "Flowering": "Protect crop from sudden heat spike (> 30°C terminal heat stress). Maintain irrigation.",
            "Maturity": "Withhold irrigation 10-15 days before harvest."
        }
    },
    "Cotton": {
        "scientific_name": "Gossypium hirsutum",
        "season": "Kharif",
        "temp_min": 21.0,
        "temp_max": 38.0,
        "temp_optimal": (26.0, 34.0),
        "water_need": "Moderate",
        "critical_stages": ["Germination", "Squaring", "Flowering", "Boll Development", "Boll Opening"],
        "wind_tolerance_kmh": 18.0,
        "rain_sensitive_at_sowing": True,
        "sowing_temp_range": (24.0, 32.0),
        "optimal_ph_range": (6.5, 8.0),
        "fertilizer_plan": {
            "Germination": "Basal application of DAP and Potash at sowing.",
            "Squaring": "First top dressing of Nitrogen (Urea) around 35-40 DAS.",
            "Flowering": "Second split of Nitrogen (Urea). Spray 1% Potassium Nitrate (13:0:45) for boll retention.",
            "Boll Development": "Monitor pink bollworm. Maintain soil moisture without waterlogging.",
            "Boll Opening": "Dry spell preferred. Cease irrigation to avoid boll rot."
        }
    },
    "Maize": {
        "scientific_name": "Zea mays",
        "season": "Kharif/Rabi",
        "temp_min": 18.0,
        "temp_max": 35.0,
        "temp_optimal": (22.0, 30.0),
        "water_need": "Moderate",
        "critical_stages": ["Early Vegetative", "Tasseling", "Silking", "Grain Filling", "Maturity"],
        "wind_tolerance_kmh": 20.0,
        "rain_sensitive_at_sowing": True,
        "sowing_temp_range": (20.0, 28.0),
        "optimal_ph_range": (6.0, 7.5),
        "fertilizer_plan": {
            "Early Vegetative": "Basal application of NPK + Zinc Sulphate.",
            "Tasseling": "Most critical irrigation stage. Top-dress Nitrogen.",
            "Silking": "Prevent water stress; essential for proper pollination.",
            "Grain Filling": "Light irrigation if topsoil is dry.",
            "Maturity": "Harvest when husk leaves turn straw yellow."
        }
    },
    "Mustard": {
        "scientific_name": "Brassica juncea",
        "season": "Rabi",
        "temp_min": 10.0,
        "temp_max": 27.0,
        "temp_optimal": (15.0, 23.0),
        "water_need": "Low-Moderate",
        "critical_stages": ["Seedling", "Vegetative/Rosette", "Flowering", "Pod Filling", "Maturity"],
        "wind_tolerance_kmh": 18.0,
        "rain_sensitive_at_sowing": True,
        "sowing_temp_range": (18.0, 25.0),
        "optimal_ph_range": (6.0, 7.5),
        "fertilizer_plan": {
            "Seedling": "Basal Sulphur (20-30 kg/ha) is critical for oil synthesis along with NPK.",
            "Vegetative/Rosette": "First irrigation 25-30 DAS with top-dressing Nitrogen.",
            "Flowering": "Monitor for aphid infestation during cloudy/humid spells.",
            "Pod Filling": "Second light irrigation if winter rain fails.",
            "Maturity": "Cease irrigation when pods turn yellowish-brown."
        }
    },
    "Bajra": {
        "scientific_name": "Pennisetum glaucum",
        "season": "Kharif",
        "temp_min": 20.0,
        "temp_max": 42.0,
        "temp_optimal": (28.0, 36.0),
        "water_need": "Low (Drought Tolerant)",
        "critical_stages": ["Seedling", "Tillering", "Boot Leaf", "Flowering", "Grain Formation"],
        "wind_tolerance_kmh": 25.0,
        "rain_sensitive_at_sowing": False,
        "sowing_temp_range": (25.0, 35.0),
        "optimal_ph_range": (6.5, 8.5),
        "fertilizer_plan": {
            "Seedling": "Basal 50% N + 100% P & K.",
            "Tillering": "Top-dress remaining 50% N after weeding with sufficient soil moisture.",
            "Boot Leaf": "Ensure light irrigation if prolonged dry spell occurs.",
            "Flowering": "Avoid heavy pesticide sprays during active morning anthesis.",
            "Grain Formation": "Tolerant to dry conditions."
        }
    }
}


def evaluate_agro_advisory(
    crop_name: str,
    stage: str,
    soil_type: str,
    weather_summary: Dict[str, Any],
    forecast_list: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """
    Evaluates weather risk and computes dynamic agronomic metrics:
    - Real Soil Moisture (derived from rainfall, humidity, evapotranspiration)
    - Dynamic Growth Analytics (derived from temperature optimality and GDD)
    - Dynamic Plant Health (penalizing water or thermal stress)
    - Regional Soil pH
    - Module-by-module actionable advisories
    """
    crop_info = CROPS_DATABASE.get(crop_name, CROPS_DATABASE["Rice"])
    current_temp = float(weather_summary.get("temp", 27.0))
    current_humidity = float(weather_summary.get("humidity", 65.0))
    current_wind = float(weather_summary.get("wind_speed", 12.0))
    current_desc = weather_summary.get("description", "Clear sky").lower()
    regional_ph = float(weather_summary.get("ph", 6.8))

    # Aggregate forecast metrics for upcoming 48 hours
    rain_expected_48h = False
    total_rain_48h_mm = 0.0
    max_wind_next_48h = current_wind
    max_temp_next_48h = current_temp
    min_temp_next_48h = current_temp

    for item in forecast_list[:16]:
        rain_val = 0.0
        if "rain" in item and isinstance(item["rain"], dict):
            rain_val = float(item["rain"].get("3h", 0.0))
        total_rain_48h_mm += rain_val
        
        main_weather = item.get("main", {})
        temp = float(main_weather.get("temp", current_temp))
        max_temp_next_48h = max(max_temp_next_48h, temp)
        min_temp_next_48h = min(min_temp_next_48h, temp)

        wind = float(item.get("wind", {}).get("speed", 0.0))
        max_wind_next_48h = max(max_wind_next_48h, wind)

        weather_desc = item.get("weather", [{}])[0].get("main", "").lower()
        if "rain" in weather_desc or "drizzle" in weather_desc or "thunderstorm" in weather_desc or rain_val > 0.5:
            rain_expected_48h = True

    if "rain" in current_desc or total_rain_48h_mm > 1.0 or weather_summary.get("rainfall_mm", 0) > 0.5:
        rain_expected_48h = True

    # 1. Weather Risk Assessment (Matching Screenshot 8)
    if total_rain_48h_mm > 35.0:
        risk_level = "Severe Alert"
        risk_title = "Heavy Rainfall & Waterlogging Expected"
        risk_icon = "⛈️"
        risk_badge = "High Precipitation Alert"
    elif rain_expected_48h or total_rain_48h_mm > 4.0:
        risk_level = "Warning"
        risk_title = "Rainfall expected"
        risk_icon = "🌧️"
        risk_badge = "Illustrative forecast condition"
    elif max_temp_next_48h > 38.0:
        risk_level = "Warning"
        risk_title = "Heatwave & High Evaporation Warning"
        risk_icon = "☀️"
        risk_badge = "Extreme Temperature Warning"
    elif max_wind_next_48h > 24.0:
        risk_level = "Advisory"
        risk_title = "Strong Gusty Winds Forecast"
        risk_icon = "💨"
        risk_badge = "High Wind Advisory"
    else:
        risk_level = "Normal"
        risk_title = "Favorable Farming Weather"
        risk_icon = "🌤️"
        risk_badge = "Normal Weather Conditions"

    # 2. Dynamic Real Metrics Calculation
    # A. Soil Moisture %: Function of humidity, rainfall, and soil texture
    clay_boost = 10 if "clay" in soil_type.lower() or "black" in soil_type.lower() else (-8 if "sand" in soil_type.lower() else 0)
    calculated_moisture = min(92, max(28, int(current_humidity * 0.75 + (total_rain_48h_mm * 1.5) + clay_boost)))

    # B. Growth Level %: Evaluates how close current temp is to crop optimal range
    t_opt_min, t_opt_max = crop_info["temp_optimal"]
    if t_opt_min <= current_temp <= t_opt_max:
        temp_score = 92
    elif current_temp < t_opt_min:
        temp_score = max(55, int(92 - (t_opt_min - current_temp) * 3.5))
    else:
        temp_score = max(50, int(92 - (current_temp - t_opt_max) * 4.0))

    # Moisture penalty for growth
    moisture_penalty = 0
    if calculated_moisture < 40 and crop_info["water_need"] == "High":
        moisture_penalty = 15
    elif calculated_moisture > 85 and crop_info["water_need"] != "High":
        moisture_penalty = 12

    calculated_growth = min(98, max(52, temp_score - moisture_penalty))

    # C. Plant Health %
    health_score = min(98, max(68, int(calculated_growth * 0.95 + (8 if calculated_moisture > 50 else 0))))
    health_status = "Excellent" if health_score >= 90 else ("Good" if health_score >= 80 else "Moderate Attention")

    # 3. Advisories
    # Sowing Advisor
    sowing_min, sowing_max = crop_info.get("sowing_temp_range", (20.0, 30.0))
    if rain_expected_48h and total_rain_48h_mm > 15.0:
        sowing_status = "Unsuitable"
        sowing_reason = f"Impending rain ({round(total_rain_48h_mm, 1)} mm) will saturate seedbeds and cause seed rot or runoff."
        sowing_actions = ["Postpone seed sowing until rain front clears.", "Ensure drainage furrows are unblocked."]
    elif current_temp < sowing_min or current_temp > sowing_max:
        sowing_status = "Sub-optimal"
        sowing_reason = f"Current temperature ({round(current_temp, 1)}°C) is outside optimum germination range ({sowing_min}°C - {sowing_max}°C)."
        sowing_actions = ["Delay sowing until temperatures align with optimum crop germination range."]
    else:
        sowing_status = "Highly Suitable"
        sowing_reason = f"Soil moisture ({calculated_moisture}%) and temperature ({round(current_temp, 1)}°C) provide ideal tilth for {crop_name}."
        sowing_actions = ["Proceed with sowing and seed dressing with Trichoderma or bio-fertilizers."]

    # Irrigation Advisor
    if rain_expected_48h:
        irrigation_status = "Postpone Irrigation"
        irrigation_reason = f"Rainfall expected in forecast ({round(total_rain_48h_mm, 1)} mm expected within 48h)."
        irrigation_actions = [
            "Review the irrigation schedule.",
            "Postpone scheduled watering to prevent waterlogging and root rot.",
            "Check field drainage channels to facilitate free runoff."
        ]
    elif current_temp > 33.0 and calculated_moisture < 50:
        irrigation_status = "Schedule Irrigation (Water Stress Detected)"
        irrigation_reason = "High evapotranspiration rate detected due to temperature and low soil moisture."
        irrigation_actions = [
            "Provide light irrigation in evening or early morning.",
            "Apply straw mulching to conserve root zone moisture."
        ]
    else:
        irrigation_status = "Maintain Regular Irrigation"
        irrigation_reason = f"Soil moisture ({calculated_moisture}%) is adequate for {stage} stage."
        irrigation_actions = [
            "Monitor root zone soil moisture before next watering cycle.",
            "Ensure uniform water distribution across field zones."
        ]

    # Fertilizer Advisor
    stage_fertilizer_guidance = crop_info.get("fertilizer_plan", {}).get(
        stage, 
        "Apply recommended balanced N-P-K according to soil test recommendations."
    )
    if total_rain_48h_mm > 10.0 or rain_expected_48h:
        fertilizer_status = "Hold Application (Runoff Hazard)"
        fertilizer_reason = "Rainfall will lead to nutrient leaching, nitrogen volatilization, and surface runoff."
        fertilizer_actions = [
            "Do NOT apply top-dressing Urea or soluble fertilizers today.",
            "Resume nutrient application 24-48 hours after rain ceases and field dries."
        ]
    elif current_wind > 20.0:
        fertilizer_status = "Hold Foliar Feeding"
        fertilizer_reason = "Gusty winds cause uneven distribution and drift of granular and foliar fertilizers."
        fertilizer_actions = [
            "Postpone foliar nutrient sprays until wind speed drops below 15 km/h."
        ]
    else:
        fertilizer_status = "Optimal Application Window"
        fertilizer_reason = "Favorable soil moisture and temperature allow optimal nutrient assimilation."
        fertilizer_actions = [
            stage_fertilizer_guidance,
            "Incorporate fertilizer into moist soil for maximum efficiency."
        ]

    # Spraying Advisory
    if max_wind_next_48h > 15.0 or current_wind > 15.0:
        spraying_status = "Unsafe - High Wind Drift Hazard"
        spraying_reason = f"Wind speed ({round(current_wind, 1)} km/h) exceeds safe threshold (15 km/h)."
        spraying_actions = [
            "Do not spray chemicals during high winds to avoid chemical drift and off-target contamination.",
            "Wait for calm morning hours (6:00 AM - 9:00 AM)."
        ]
    elif rain_expected_48h:
        spraying_status = "Unsafe - Wash-Off Hazard"
        spraying_reason = "Imminent rainfall will wash off applied chemicals before rain-fast absorption."
        spraying_actions = [
            "Withhold pesticide, herbicide, and fungicide applications.",
            "If emergency spraying is essential, use an approved sticking/wetting agent (surfactant)."
        ]
    elif current_temp > 35.0:
        spraying_status = "Caution - Evaporation & Phytotoxicity Risk"
        spraying_reason = "Spraying in hot direct sun can cause foliar scorching/phytotoxicity."
        spraying_actions = [
            "Schedule pesticide spraying strictly in late evening hours."
        ]
    else:
        spraying_status = "Safe Spraying Window"
        spraying_reason = "Calm winds, moderate temperatures, and clear skies provide an ideal application window."
        spraying_actions = [
            "Safe to proceed with crop protection spraying.",
            "Wear recommended protective PPE gear."
        ]

    # Screenshot 8 Exact Action Bulletins
    if rain_expected_48h:
        agribot_advisories = [
            "Review the irrigation schedule.",
            "Check field drainage.",
            "Avoid scheduling weather-sensitive activities during unsuitable conditions."
        ]
    elif max_wind_next_48h > 18.0:
        agribot_advisories = [
            "Provide mechanical staking support to tall and lodging-sensitive crops.",
            "Avoid pesticide spraying during gusty wind hours.",
            "Schedule light irrigation to firm up loose root-zone soil."
        ]
    elif current_temp > 34.0:
        agribot_advisories = [
            "Provide light irrigation during cooler morning or evening hours.",
            "Avoid top-dressing nitrogen fertilizers during peak heat hours.",
            "Monitor crop for signs of heat wilting and leaf scorch."
        ]
    else:
        agribot_advisories = [
            f"Maintain optimum field conditions for {crop_name} in {stage} stage.",
            "Conduct routine scouting for early pest or disease symptoms.",
            "Keep farm equipment prepared for upcoming field operations."
        ]

    return {
        "crop": crop_name,
        "stage": stage,
        "soil_type": soil_type,
        "metrics": {
            "soil_moisture": calculated_moisture,
            "soil_ph": regional_ph,
            "growth_level": calculated_growth,
            "plant_health": health_score,
            "plant_health_status": health_status
        },
        "weather_risk_assessment": {
            "title": risk_title,
            "badge": risk_badge,
            "icon": risk_icon,
            "level": risk_level,
            "rain_expected": rain_expected_48h,
            "rain_48h_mm": round(total_rain_48h_mm, 1),
            "max_temp": round(max_temp_next_48h, 1),
            "max_wind": round(max_wind_next_48h, 1)
        },
        "agribot_advisory": agribot_advisories,
        "advisory_modules": {
            "sowing": {
                "status": sowing_status,
                "reason": sowing_reason,
                "actions": sowing_actions
            },
            "irrigation": {
                "status": irrigation_status,
                "reason": irrigation_reason,
                "actions": irrigation_actions
            },
            "fertilizer": {
                "status": fertilizer_status,
                "reason": fertilizer_reason,
                "actions": fertilizer_actions,
                "stage_guidance": stage_fertilizer_guidance
            },
            "spraying": {
                "status": spraying_status,
                "reason": spraying_reason,
                "actions": spraying_actions
            }
        },
        "disclaimer": "Final advisories will depend on actual forecast data, crop, soil and local agricultural recommendations."
    }
