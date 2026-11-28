"""
Automated Test Suite for AgriBot Machine Learning Crop Recommendation
Verifies:
- Dataset existence and integrity
- Trained Random Forest model loading
- Model inference and output contract
- FastAPI /api/recommend-crop endpoint (valid and invalid inputs)
"""

import os
import unittest
import pandas as pd
from pathlib import Path
from fastapi.testclient import TestClient

# Ensure project root is on sys.path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from backend.main import app
from backend.services.crop_recommender import predict_crop, load_model, MODEL_PATH, DATA_DIR

client = TestClient(app)

class TestCropRecommendationML(unittest.TestCase):

    def test_01_dataset_integrity(self):
        """Verify the Crop_recommendation.csv dataset has 2,200 rows and 8 features."""
        csv_path = os.path.join(DATA_DIR, "Crop_recommendation.csv")
        self.assertTrue(os.path.exists(csv_path), f"Dataset missing at {csv_path}")
        df = pd.read_csv(csv_path)
        self.assertEqual(df.shape, (2200, 8))
        self.assertEqual(df.isnull().sum().sum(), 0)
        self.assertEqual(len(df['label'].unique()), 22)

    def test_02_model_loading(self):
        """Verify model file exists and loads properly."""
        self.assertTrue(os.path.exists(MODEL_PATH), f"Model file missing at {MODEL_PATH}")
        model, metrics = load_model()
        self.assertIsNotNone(model)
        self.assertEqual(len(model.classes_), 22)
        self.assertIsNotNone(metrics)
        self.assertGreaterEqual(metrics.get("test_accuracy", 0), 0.95)

    def test_03_prediction_inference(self):
        """Test inference directly with Rice input conditions."""
        res = predict_crop(
            N=90.0, P=42.0, K=43.0,
            temperature=20.87, humidity=82.0, ph=6.5, rainfall=202.93
        )
        self.assertTrue(res["success"])
        self.assertEqual(res["recommended_crop"], "rice")
        self.assertIn("confidence_percent", res)
        self.assertGreater(res["confidence_percent"], 50.0)
        self.assertIn("crop_title", res)
        self.assertIn("top_alternatives", res)
        self.assertIn("input_features", res)
        self.assertEqual(res["model_info"]["algorithm"], "Random Forest Classifier")

    def test_04_prediction_different_crop(self):
        """Test inference with Cotton input conditions."""
        res = predict_crop(
            N=120.0, P=40.0, K=20.0,
            temperature=25.0, humidity=80.0, ph=7.0, rainfall=80.0
        )
        self.assertTrue(res["success"])
        self.assertEqual(res["recommended_crop"], "cotton")

    def test_05_api_valid_request(self):
        """Test POST /api/recommend-crop with valid payload."""
        payload = {
            "N": 90.0,
            "P": 42.0,
            "K": 43.0,
            "temperature": 20.87,
            "humidity": 82.0,
            "ph": 6.5,
            "rainfall": 202.93
        }
        response = client.post("/api/recommend-crop", json=payload)
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data["success"])
        self.assertEqual(data["recommended_crop"], "rice")
        self.assertIn("confidence_percent", data)

    def test_06_api_invalid_request_missing_field(self):
        """Test POST /api/recommend-crop with missing parameters returns 422 Unprocessable Entity."""
        payload = {
            "N": 90.0,
            "P": 42.0
            # Missing K, temperature, humidity, ph, rainfall
        }
        response = client.post("/api/recommend-crop", json=payload)
        self.assertEqual(response.status_code, 422)

    def test_07_api_invalid_request_out_of_bounds(self):
        """Test POST /api/recommend-crop with negative value or impossible pH returns 422."""
        payload = {
            "N": -50.0, # Negative Nitrogen
            "P": 42.0,
            "K": 43.0,
            "temperature": 25.0,
            "humidity": 80.0,
            "ph": 18.0, # pH cannot be > 14
            "rainfall": 100.0
        }
        response = client.post("/api/recommend-crop", json=payload)
        self.assertEqual(response.status_code, 422)

    def test_08_health_endpoint_reports_ml(self):
        """Verify /api/health confirms ML model readiness."""
        response = client.get("/api/health")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data.get("ml_crop_recommendation_loaded"))

if __name__ == "__main__":
    unittest.main()
