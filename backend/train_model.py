"""
AgriBot Crop Recommendation Model Training Script
Algorithm: Random Forest Classifier
Features: Nitrogen (N), Phosphorus (P), Potassium (K), Temperature, Humidity, Soil pH, Rainfall
Target: Recommended Crop (22 agricultural crop classes)

Designed for B.Tech CSE Minor Project - Clean, Modular, and Well-Documented
"""

import os
import json
import joblib
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

def train_crop_recommendation_model():
    print("=" * 60)
    print("   AgriBot ML: Crop Recommendation Training Pipeline")
    print("=" * 60)

    # 1. Paths configuration
    current_dir = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(current_dir, "data")
    os.makedirs(data_dir, exist_ok=True)

    dataset_path = os.path.join(data_dir, "Crop_recommendation.csv")
    model_output_path = os.path.join(data_dir, "crop_recommendation_rf.joblib")
    metrics_output_path = os.path.join(data_dir, "model_metrics.json")

    # 2. Load dataset
    print(f"\n[Step 1] Loading dataset from: {dataset_path}")
    if not os.path.exists(dataset_path):
        raise FileNotFoundError(f"Dataset not found at {dataset_path}. Please ensure Crop_recommendation.csv is present.")

    df = pd.read_csv(dataset_path)
    print(f"Dataset loaded successfully. Shape: {df.shape} (Rows: {df.shape[0]}, Columns: {df.shape[1]})")

    # 3. Data Inspection & Cleaning
    print("\n[Step 2] Data Inspection & Quality Checks:")
    missing_vals = df.isnull().sum().sum()
    duplicate_rows = df.duplicated().sum()
    print(f" - Missing values count: {missing_vals}")
    print(f" - Duplicate records count: {duplicate_rows}")

    feature_cols = ['N', 'P', 'K', 'temperature', 'humidity', 'ph', 'rainfall']
    target_col = 'label'

    X = df[feature_cols]
    y = df[target_col]

    classes = sorted(y.unique().tolist())
    print(f" - Unique crop categories: {len(classes)} classes")
    print(f" - Features: {feature_cols}")

    # 4. Train-Test Split (80% Train, 20% Test with stratification)
    print("\n[Step 3] Splitting dataset into 80% Training and 20% Testing sets...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42, stratify=y
    )
    print(f" - Training samples: {X_train.shape[0]}")
    print(f" - Testing samples:  {X_test.shape[0]}")

    # 5. Train Random Forest Classifier
    print("\n[Step 4] Training Random Forest Classifier (n_estimators=100, random_state=42)...")
    rf_model = RandomForestClassifier(
        n_estimators=100,
        criterion="gini",
        max_depth=None,
        min_samples_split=2,
        min_samples_leaf=1,
        random_state=42,
        n_jobs=-1
    )
    rf_model.fit(X_train, y_train)
    print("Model training completed successfully.")

    # 6. Model Evaluation
    print("\n[Step 5] Evaluating Model Performance:")
    y_train_pred = rf_model.predict(X_train)
    y_test_pred = rf_model.predict(X_test)

    train_acc = float(accuracy_score(y_train, y_train_pred))
    test_acc = float(accuracy_score(y_test, y_test_pred))

    print(f" - Training Accuracy: {train_acc * 100:.2f}%")
    print(f" - Testing Accuracy:  {test_acc * 100:.2f}%")

    # Classification Report
    clf_report_text = classification_report(y_test, y_test_pred, digits=4)
    clf_report_dict = classification_report(y_test, y_test_pred, output_dict=True)
    print("\nDetailed Classification Report:")
    print(clf_report_text)

    # Confusion Matrix
    conf_matrix = confusion_matrix(y_test, y_test_pred, labels=classes)
    print("\nConfusion Matrix Shape:", conf_matrix.shape)

    # Feature Importance
    feature_importances = dict(zip(feature_cols, [round(float(val), 4) for val in rf_model.feature_importances_]))
    print("\nFeature Importances (Gini importance):")
    for feat, imp in sorted(feature_importances.items(), key=lambda x: x[1], reverse=True):
        print(f" - {feat:12s}: {imp * 100:.2f}%")

    # 7. Model Serialization (Joblib)
    print(f"\n[Step 6] Saving trained model to: {model_output_path}")
    joblib.dump(rf_model, model_output_path)
    print("Model successfully serialized with Joblib.")

    # 8. Save Metrics & Metadata for API & Documentation
    metadata = {
        "model_type": "Random Forest Classifier",
        "algorithm": "RandomForestClassifier",
        "n_estimators": 100,
        "random_state": 42,
        "features": feature_cols,
        "classes": classes,
        "total_classes": len(classes),
        "total_samples": len(df),
        "training_samples": len(X_train),
        "testing_samples": len(X_test),
        "train_accuracy": train_acc,
        "test_accuracy": test_acc,
        "feature_importances": feature_importances,
        "classification_summary": {
            "macro_avg_f1": clf_report_dict["macro avg"]["f1-score"],
            "weighted_avg_f1": clf_report_dict["weighted avg"]["f1-score"],
            "macro_avg_precision": clf_report_dict["macro avg"]["precision"],
            "macro_avg_recall": clf_report_dict["macro avg"]["recall"]
        }
    }

    with open(metrics_output_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)
    print(f"Model evaluation metadata saved to: {metrics_output_path}")

    # 9. Test prediction check with sample input
    sample_input = [[90, 42, 43, 20.87, 82.00, 6.50, 202.93]]
    prediction = rf_model.predict(sample_input)[0]
    probabilities = rf_model.predict_proba(sample_input)[0]
    confidence = float(np.max(probabilities))
    print("\n[Step 7] Verification Test with Sample Input:")
    print(f" - Input: N=90, P=42, K=43, Temp=20.87°C, Humidity=82.0%, pH=6.5, Rain=202.9mm")
    print(f" - Predicted Crop: {prediction.upper()} (Confidence: {confidence * 100:.2f}%)")

    print("\n" + "=" * 60)
    print("   ML Training Pipeline Successfully Completed!")
    print("=" * 60)

if __name__ == "__main__":
    train_crop_recommendation_model()
