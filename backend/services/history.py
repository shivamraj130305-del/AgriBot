"""
Advisory History & User Storage Service.
Persists advisory evaluations and contact messages to Supabase or local JSON cache.
"""

import os
import json
import httpx
from datetime import datetime
from typing import Dict, Any, List

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
os.makedirs(DATA_DIR, exist_ok=True)

HISTORY_FILE = os.path.join(DATA_DIR, "advisory_history.json")
CONTACT_FILE = os.path.join(DATA_DIR, "contact_messages.json")


def _read_local_json(file_path: str) -> List[Dict[str, Any]]:
    if not os.path.exists(file_path):
        return []
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []


def _write_local_json(file_path: str, data: List[Dict[str, Any]]):
    try:
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
    except Exception as e:
        print(f"Error saving to {file_path}: {e}")


async def save_advisory_history(user_email: str, crop: str, location: str, advisory_data: Dict[str, Any]) -> Dict[str, Any]:
    """Persists an advisory run to Supabase or local cache."""
    timestamp = datetime.utcnow().isoformat()
    record = {
        "id": f"adv_{int(datetime.utcnow().timestamp()*1000)}",
        "user_email": user_email or "guest_farmer",
        "crop": crop,
        "location": location,
        "risk_title": advisory_data.get("weather_risk_assessment", {}).get("title"),
        "risk_level": advisory_data.get("weather_risk_assessment", {}).get("level"),
        "advisory": advisory_data.get("agribot_advisory", []),
        "full_data": advisory_data,
        "created_at": timestamp
    }

    supabase_url = os.getenv("SUPABASE_URL", "")
    supabase_key = os.getenv("SUPABASE_KEY", "")

    if supabase_url and not supabase_url.startswith("https://your-"):
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                res = await client.post(
                    f"{supabase_url}/rest/v1/advisory_history",
                    headers={
                        "apikey": supabase_key,
                        "Authorization": f"Bearer {supabase_key}",
                        "Content-Type": "application/json",
                        "Prefer": "return=representation"
                    },
                    json=record
                )
                if res.status_code in [200, 201]:
                    return record
        except Exception:
            pass

    # Local fallback
    local_history = _read_local_json(HISTORY_FILE)
    local_history.insert(0, record)
    _write_local_json(HISTORY_FILE, local_history[:100])  # keep last 100
    return record


async def get_advisory_history(user_email: str = None) -> List[Dict[str, Any]]:
    """Retrieves advisory history for user or all recent."""
    supabase_url = os.getenv("SUPABASE_URL", "")
    supabase_key = os.getenv("SUPABASE_KEY", "")

    if supabase_url and not supabase_url.startswith("https://your-"):
        try:
            query = "?order=created_at.desc&limit=20"
            if user_email:
                query += f"&user_email=eq.{user_email}"
            async with httpx.AsyncClient(timeout=5.0) as client:
                res = await client.get(
                    f"{supabase_url}/rest/v1/advisory_history{query}",
                    headers={
                        "apikey": supabase_key,
                        "Authorization": f"Bearer {supabase_key}"
                    }
                )
                if res.status_code == 200:
                    return res.json()
        except Exception:
            pass

    # Local fallback
    local_history = _read_local_json(HISTORY_FILE)
    if user_email and user_email != "guest":
        return [r for r in local_history if r.get("user_email") == user_email]
    return local_history[:20]


async def save_contact_message(name: str, email: str, phone: str, message: str) -> Dict[str, Any]:
    """Records a farmer inquiry or contact feedback."""
    timestamp = datetime.utcnow().isoformat()
    record = {
        "name": name,
        "email": email,
        "phone": phone,
        "message": message,
        "submitted_at": timestamp
    }

    supabase_url = os.getenv("SUPABASE_URL", "")
    supabase_key = os.getenv("SUPABASE_KEY", "")

    if supabase_url and not supabase_url.startswith("https://your-"):
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                await client.post(
                    f"{supabase_url}/rest/v1/contact_messages",
                    headers={
                        "apikey": supabase_key,
                        "Authorization": f"Bearer {supabase_key}",
                        "Content-Type": "application/json"
                    },
                    json=record
                )
        except Exception:
            pass

    # Local fallback
    local_contacts = _read_local_json(CONTACT_FILE)
    local_contacts.insert(0, record)
    _write_local_json(CONTACT_FILE, local_contacts)
    return {"success": True, "message": "Inquiry recorded successfully."}
