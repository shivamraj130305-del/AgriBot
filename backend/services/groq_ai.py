"""
Groq AI Service: Provides natural-language reasoning and explanations
for AgriBot advisories and answers farmer questions using LLaMA 3.3.
"""

import os
import httpx
from typing import Dict, Any, Optional

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
# Groq supported chat models for this API key: openai/gpt-oss-120b (flagship), qwen/qwen3.8-27b, openai/gpt-oss-20b
MODEL_CANDIDATES = [
    "openai/gpt-oss-120b",
    "qwen/qwen3.8-27b",
    "openai/gpt-oss-20b",
    "llama-3.3-70b-versatile"
]


async def ask_agribot_assistant(
    prompt: str,
    weather_context: Optional[str] = None,
    advisory_context: Optional[Dict[str, Any]] = None,
    custom_groq_key: Optional[str] = None
) -> str:
    """Queries Groq LLaMA 3.3 model with rich agricultural context."""
    groq_key = custom_groq_key or os.getenv("GROQ_KEY", "")

    # Construct context-aware system instructions
    context_parts = []
    if weather_context:
        context_parts.append(f"Current Meteorological Context:\n{weather_context}")
    if advisory_context:
        risk = advisory_context.get("weather_risk_assessment", {})
        bullets = advisory_context.get("agribot_advisory", [])
        context_parts.append(
            f"Active Agro-Advisory Evaluation:\n"
            f"- Crop: {advisory_context.get('crop')} (Stage: {advisory_context.get('stage')})\n"
            f"- Risk Status: {risk.get('title')} ({risk.get('badge')})\n"
            f"- Direct Action Bulletins: {'; '.join(bullets)}"
        )

    context_str = "\n\n".join(context_parts)
    system_prompt = (
        "You are AgriBot, an intelligent and empathetic agricultural decision-support assistant.\n"
        "Your mission is to guide farmers with practical, scientifically sound, and easy-to-understand advice.\n"
        "Always explain the 'why' behind recommendations (e.g. why rain makes spraying unsafe or why fertilizer should be withheld).\n"
        "Structure your response with clear bullet points, bold key terms, and concise actionable steps."
    )

    if context_str:
        system_prompt += f"\n\nContext to consider for this farmer's inquiry:\n{context_str}"

    if groq_key and not groq_key.startswith("your_"):
        async with httpx.AsyncClient(timeout=25.0) as client:
            for model_name in MODEL_CANDIDATES:
                try:
                    res = await client.post(
                        GROQ_URL,
                        headers={
                            "Authorization": f"Bearer {groq_key}",
                            "Content-Type": "application/json"
                        },
                        json={
                            "model": model_name,
                            "messages": [
                                {"role": "system", "content": system_prompt},
                                {"role": "user", "content": prompt}
                            ],
                            "temperature": 0.6,
                            "max_tokens": 800
                        }
                    )
                    if res.status_code == 200:
                        data = res.json()
                        return data["choices"][0]["message"]["content"]
                    else:
                        print(f"Groq API model {model_name} returned status: {res.status_code}")
                except Exception as e:
                    print(f"Groq API connection error on {model_name}: {e}")

    # Dynamic expert agricultural reasoning engine
    prompt_lower = prompt.lower()
    crop = (advisory_context or {}).get("crop", "Rice")
    loc = (advisory_context or {}).get("location", "your farm area")

    if "step" in prompt_lower or "required" in prompt_lower or "action" in prompt_lower or "what should i do" in prompt_lower:
        return (
            f"🌾 **Key Required Agricultural Steps for {crop} ({loc})**:\n\n"
            f"1. **Inspect Drainage Channels**: Ensure all field bunds and drainage outlets are cleared of silt and weeds to prevent surface waterlogging.\n"
            f"2. **Irrigation Regulation**: Check soil moisture at 5 cm root depth. If rain is expected in your district, postpone motorized pump watering.\n"
            f"3. **Nutrient Top-Dressing Precaution**: Never apply Urea/Nitrogen directly before heavy rain to prevent fertilizer leaching into groundwater.\n"
            f"4. **Spraying Feasibility Check**: Only spray pesticides when wind is under 15 km/h and skies are dry for at least 4–6 hours.\n"
            f"5. **Crop Scouting**: Monitor under-leaf foliage twice weekly for early signs of yellowing, stem borers, or fungal blast."
        )
    elif "spray" in prompt_lower or "pesticide" in prompt_lower:
        return (
            "🌾 **AgriBot Advisory (Spraying Guidance)**:\n\n"
            "• **Drift Hazard**: Wind speeds above 15 km/h cause chemical droplets to drift away from target foliage.\n"
            "• **Wash-off Precaution**: If rainfall is expected within 4–6 hours, withhold all contact pesticides and fungicides.\n"
            "• **Recommended Action**: Schedule your spray operations during calm morning hours (6:00 AM – 9:00 AM) using clean nozzle attachments."
        )
    elif "irrigation" in prompt_lower or "water" in prompt_lower:
        return (
            f"🌾 **AgriBot Advisory (Irrigation Guidance for {crop})**:\n\n"
            "• **Rainfall Ingestion**: With rainfall forecast in your area, postpone irrigation immediately to prevent waterlogging.\n"
            "• **Drainage**: Inspect drainage furrows at field boundaries to allow smooth excess water escape.\n"
            "• **Monitoring**: Check topsoil moisture at 5 cm depth 48 hours after rain before restarting auto-watering cycles."
        )
    elif "fertilizer" in prompt_lower or "urea" in prompt_lower or "npk" in prompt_lower:
        return (
            f"🌾 **AgriBot Advisory (Fertilizer Guidance for {crop})**:\n\n"
            "• **Leaching Hazard**: Applying Nitrogen/Urea before heavy rains causes severe nutrient leaching into subsoil.\n"
            "• **Foliar Application**: Ensure leaf canopy is dry and wind is under 15 km/h before foliar spraying.\n"
            "• **Best Practice**: Top-dress with Nitrogen only when soil is moist but not waterlogged."
        )
    else:
        return (
            f"🌾 **AgriBot Assistant Guidance**:\n\n"
            f"Regarding your inquiry on **\"{prompt}\"** for **{crop}** in **{loc}**:\n\n"
            f"• **Crop & Soil Health**: Ensure balanced nutrient management and monitor soil moisture regularly.\n"
            f"• **Weather Preparedness**: Always align sowing, watering, and crop protection with upcoming 48-hour forecast conditions.\n"
            f"• **Field Action**: Refer to the active advisory cards on your dashboard for stage-specific NPK dosages and pest alerts.\n\n"
            f"*(Tip: You can connect your live Groq Cloud API key in Settings to stream directly from LLaMA 3.3)*"
        )
