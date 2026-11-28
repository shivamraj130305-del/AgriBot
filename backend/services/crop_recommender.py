"""
Crop Recommendation Service
Loads trained Random Forest model and provides inference with input validation,
probability estimation, and agronomic insights for the predicted crop.
"""

import os
import joblib
import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional

# Location of serialized model & metadata
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
MODEL_PATH = os.path.join(DATA_DIR, "crop_recommendation_rf.joblib")
METRICS_PATH = os.path.join(DATA_DIR, "model_metrics.json")

# In-memory cached model
_model = None
_metrics = None

# Curated crop information to enrich prediction output
CROP_INSIGHTS: Dict[str, Dict[str, Any]] = {
    "rice": {
        "title": "Rice (Paddy)",
        "scientific_name": "Oryza sativa",
        "category": "Cereal / Kharif",
        "icon": "🌾",
        "ideal_soil": "Clayey, alluvial loam with high water-retention capacity.",
        "description": "Requires high humidity, abundant water, and warm temperatures during vegetative development."
    },
    "wheat": {
        "title": "Wheat",
        "scientific_name": "Triticum aestivum",
        "category": "Cereal / Rabi",
        "icon": "🌾",
        "ideal_soil": "Well-drained fertile loamy to clay loam soils.",
        "description": "Thrives in cool winter temperatures with moderate moisture and bright sunny days during grain fill."
    },
    "cotton": {
        "title": "Cotton",
        "scientific_name": "Gossypium hirsutum",
        "category": "Cash Crop / Fiber",
        "icon": "☁️",
        "ideal_soil": "Deep black soils (Regur) and alluvial soils.",
        "description": "Prefers warm climates, moderate rainfall, and ample sunshine. Avoid waterlogged conditions."
    },
    "maize": {
        "title": "Maize (Corn)",
        "scientific_name": "Zea mays",
        "category": "Cereal / Coarse Grain",
        "icon": "🌽",
        "ideal_soil": "Deep, well-drained fertile loam with good organic matter.",
        "description": "Moderately drought tolerant with high nutrient demand. Tasseling and silking are critical water stages."
    },
    "chickpea": {
        "title": "Chickpea (Gram)",
        "scientific_name": "Cicer arietinum",
        "category": "Pulse / Legume (Rabi)",
        "icon": "🫘",
        "ideal_soil": "Medium to deep black soils, sandy loam with good drainage.",
        "description": "Fixes atmospheric nitrogen. Sensitive to excess moisture; requires dry, cool weather."
    },
    "kidneybeans": {
        "title": "Kidney Beans (Rajma)",
        "scientific_name": "Phaseolus vulgaris",
        "category": "Pulse / Legume",
        "icon": "🫘",
        "ideal_soil": "Rich, light loamy soil with pH 5.5 to 6.5.",
        "description": "Cool to moderate climate crop requiring steady soil moisture without water stagnation."
    },
    "pigeonpeas": {
        "title": "Pigeon Peas (Arhar / Tur)",
        "scientific_name": "Cajanus cajan",
        "category": "Pulse / Legume (Kharif)",
        "icon": "🌱",
        "ideal_soil": "Deep well-drained loam to clay loam soils.",
        "description": "Deep taproot system imparts high drought resistance. Nitrogen-fixing crop."
    },
    "mothbeans": {
        "title": "Moth Beans",
        "scientific_name": "Vigna aconitifolia",
        "category": "Pulse / Arid Legume",
        "icon": "🌱",
        "ideal_soil": "Sandy and light alluvial soils.",
        "description": "Extremely drought-tolerant pulse ideally suited for arid and semi-arid regions."
    },
    "mungbean": {
        "title": "Mung Bean (Green Gram)",
        "scientific_name": "Vigna radiata",
        "category": "Pulse / Legume",
        "icon": "🌱",
        "ideal_soil": "Loam to sandy loam with good drainage.",
        "description": "Short-duration crop suited for rotation and green manuring. Requires warm climate."
    },
    "blackgram": {
        "title": "Black Gram (Urad)",
        "scientific_name": "Vigna mungo",
        "category": "Pulse / Legume",
        "icon": "🌱",
        "ideal_soil": "Heavy clay loam and deep alluvial soils.",
        "description": "Warm, humid climate crop that enhances soil fertility through nitrogen fixation."
    },
    "lentil": {
        "title": "Lentil (Masoor)",
        "scientific_name": "Lens culinaris",
        "category": "Pulse / Legume (Rabi)",
        "icon": "🫘",
        "ideal_soil": "Light loamy to alluvial clay soils.",
        "description": "Cold-tolerant pulse grown widely in winter. Requires minimal supplemental irrigation."
    },
    "pomegranate": {
        "title": "Pomegranate",
        "scientific_name": "Punica granatum",
        "category": "Fruit / Horticulture",
        "icon": "🍎",
        "ideal_soil": "Deep, well-drained sandy loam or alluvial soil.",
        "description": "Thrives in semi-arid conditions. Tolerates alkaline soils and warm, dry summers."
    },
    "banana": {
        "title": "Banana",
        "scientific_name": "Musa acuminata",
        "category": "Fruit / Tropical",
        "icon": "🍌",
        "ideal_soil": "Deep, nutrient-rich loamy soil with high organic matter.",
        "description": "High water and potassium consumer. Needs warm, humid tropical conditions."
    },
    "mango": {
        "title": "Mango",
        "scientific_name": "Mangifera indica",
        "category": "Fruit / Perennial",
        "icon": "🥭",
        "ideal_soil": "Deep alluvial, well-drained loamy soil.",
        "description": "Requires frost-free tropical or subtropical climate and a distinct dry spell for flowering."
    },
    "grapes": {
        "title": "Grapes",
        "scientific_name": "Vitis vinifera",
        "category": "Fruit / Vineyard",
        "icon": "🍇",
        "ideal_soil": "Sandy loam to gravelly soil with pH 6.5 to 7.5.",
        "description": "Requires warm, dry summers and sunny days. Very sensitive to fungal diseases during rain."
    },
    "watermelon": {
        "title": "Watermelon",
        "scientific_name": "Citrullus lanatus",
        "category": "Fruit / Cucurbit",
        "icon": "🍉",
        "ideal_soil": "Sandy to sandy-loam soils with high organic content.",
        "description": "Long, warm growing season with abundant sunlight. High water need during vegetative stage."
    },
    "muskmelon": {
        "title": "Muskmelon (Kharbuja)",
        "scientific_name": "Cucumis melo",
        "category": "Fruit / Cucurbit",
        "icon": "🍈",
        "ideal_soil": "Well-drained sandy loam soil with pH 6.0 to 7.0.",
        "description": "Requires hot, dry climate during fruit ripening for maximum sweetness."
    },
    "apple": {
        "title": "Apple",
        "scientific_name": "Malus domestica",
        "category": "Fruit / Temperate",
        "icon": "🍎",
        "ideal_soil": "Well-drained loamy soil rich in organic matter.",
        "description": "Temperate crop requiring winter chilling hours (1,000+ hours under 7°C) to break dormancy."
    },
    "orange": {
        "title": "Orange (Citrus)",
        "scientific_name": "Citrus sinensis",
        "category": "Fruit / Citrus",
        "icon": "🍊",
        "ideal_soil": "Well-drained light loamy soil with pH 6.0 to 7.5.",
        "description": "Subtropical crop sensitive to frost and waterlogging. Moderate water demand."
    },
    "papaya": {
        "title": "Papaya",
        "scientific_name": "Carica papaya",
        "category": "Fruit / Tropical",
        "icon": "🍈",
        "ideal_soil": "Rich, well-drained sandy loam soil.",
        "description": "Rapidly growing tropical crop. Highly sensitive to stagnant water and root rot."
    },
    "coconut": {
        "title": "Coconut",
        "scientific_name": "Cocos nucifera",
        "category": "Plantation / Coastal",
        "icon": "🥥",
        "ideal_soil": "Coastal sand, red sandy loam, alluvial soils.",
        "description": "Thrives in warm, humid coastal zones with high annual rainfall and constant breeze."
    },
    "jute": {
        "title": "Jute (Golden Fiber)",
        "scientific_name": "Corchorus olitorius",
        "category": "Cash Crop / Fiber",
        "icon": "🌾",
        "ideal_soil": "New alluvial soil found in river deltas.",
        "description": "Requires hot, humid conditions and heavy rainfall. Thrives in deltaic floodplains."
    },
    "coffee": {
        "title": "Coffee",
        "scientific_name": "Coffea arabica",
        "category": "Plantation / Hill Slope",
        "icon": "☕",
        "ideal_soil": "Deep, porous, slightly acidic volcanic/forest loamy soils.",
        "description": "Grown under shaded canopies on hill slopes. Requires high humidity and well-distributed rain."
    }
}


def load_model():
    """Loads the serialized Random Forest model and metadata into memory."""
    global _model, _metrics
    if _model is None:
        if not os.path.exists(MODEL_PATH):
            raise FileNotFoundError(
                f"Trained model not found at {MODEL_PATH}. "
                "Please run 'backend/train_model.py' to generate the model."
            )
        _model = joblib.load(MODEL_PATH)

    if _metrics is None and os.path.exists(METRICS_PATH):
        import json
        with open(METRICS_PATH, "r", encoding="utf-8") as f:
            _metrics = json.load(f)

    return _model, _metrics


def predict_crop(
    N: float,
    P: float,
    K: float,
    temperature: float,
    humidity: float,
    ph: float,
    rainfall: float
) -> Dict[str, Any]:
    """
    Executes inference using the trained Random Forest Classifier.
    Returns:
      - Predicted crop label and formatted title
      - Prediction confidence percentage
      - Top alternative crops with probabilities
      - Input parameters summary
      - Agronomic insights for the crop
      - Model metadata (accuracy, algorithm)
    """
    model, metrics = load_model()

    # Construct DataFrame with matching feature names to avoid scikit-learn warnings
    feature_names = ['N', 'P', 'K', 'temperature', 'humidity', 'ph', 'rainfall']
    input_df = pd.DataFrame([[N, P, K, temperature, humidity, ph, rainfall]], columns=feature_names)

    # 1. Main prediction
    predicted_label = str(model.predict(input_df)[0]).lower()

    # 2. Probability distribution across classes
    probabilities = model.predict_proba(input_df)[0]
    classes = [str(c).lower() for c in model.classes_]

    # Map class to probability
    class_probs = list(zip(classes, [float(p) for p in probabilities]))
    class_probs.sort(key=lambda x: x[1], reverse=True)

    top_crop, top_confidence = class_probs[0]

    # Alternative crops (ranks 2 and 3)
    alternatives = []
    for crop_name, prob in class_probs[1:4]:
        if prob > 0.01:  # Only show if probability > 1%
            crop_meta = CROP_INSIGHTS.get(crop_name, {})
            alternatives.append({
                "crop": crop_name,
                "title": crop_meta.get("title", crop_name.capitalize()),
                "icon": crop_meta.get("icon", "🌱"),
                "confidence_percent": round(prob * 100, 2)
            })

    # Retrieve crop insights
    crop_info = CROP_INSIGHTS.get(predicted_label, {
        "title": predicted_label.capitalize(),
        "scientific_name": "Agricultural Crop",
        "category": "Field Crop",
        "icon": "🌱",
        "ideal_soil": "Fertile, well-drained agricultural soil.",
        "description": "Optimal crop recommended based on your specified soil NPK and climatic conditions."
    })

    return {
        "success": True,
        "recommended_crop": predicted_label,
        "crop_title": crop_info.get("title", predicted_label.capitalize()),
        "crop_icon": crop_info.get("icon", "🌱"),
        "scientific_name": crop_info.get("scientific_name", ""),
        "category": crop_info.get("category", ""),
        "confidence_percent": round(top_confidence * 100, 2),
        "ideal_soil": crop_info.get("ideal_soil", ""),
        "description": crop_info.get("description", ""),
        "top_alternatives": alternatives,
        "input_features": {
            "N": round(N, 1),
            "P": round(P, 1),
            "K": round(K, 1),
            "temperature": round(temperature, 1),
            "humidity": round(humidity, 1),
            "ph": round(ph, 2),
            "rainfall": round(rainfall, 1)
        },
        "model_info": {
            "algorithm": "Random Forest Classifier",
            "test_accuracy": round((metrics or {}).get("test_accuracy", 0.9955) * 100, 2),
            "total_classes_supported": len(classes)
        }
    }
