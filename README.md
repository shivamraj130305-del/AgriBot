# 🌾 AgriBot – ML-Based Crop Recommendation and Weather Advisory System

AgriBot is an intelligent, AI-powered Precision Agriculture & Agro-Decision Support System (Agro-DSS). Inspired by **IMD/ICAR Meghdoot** and modern precision farming dashboards, the system combines real-time weather analytics, multi-day meteorological forecasting, deterministic agronomic decision logic, conversational AI powered by **Groq LLaMA 3.3**, and a genuine Machine Learning **Random Forest Classifier** for data-driven crop recommendations.

---

## 1. Project Introduction
In modern agriculture, crop selection is often influenced by traditional habits rather than data-driven agro-ecological analysis. Incorrect crop selection leads to poor yields, financial losses, and excessive fertilizer consumption. **AgriBot** addresses this fundamental challenge by combining machine learning, real-time meteorological observations, and agronomic knowledge to provide actionable guidance directly to farmers, researchers, and agronomists.

---

## 2. Problem Statement
Farmers in diverse agro-climatic zones frequently encounter:
1. **Sub-optimal Crop Selection**: Lack of access to soil-specific N-P-K nutrient profiles and localized rainfall/temperature compatibility.
2. **Weather Uncertainty**: Changing rainfall patterns and sudden temperature spikes damage standing crops during sensitive growth stages.
3. **Nutrient & Chemical Inefficiency**: Applying Urea/Nitrogen right before flash floods causes leaching into groundwater; spraying pesticides during windy or rainy periods leads to chemical runoff and drift hazards.
4. **Lack of Accessible Decision Support**: Agricultural information is fragmented across scientific journals, government bulletins, and weather portals without a unified interactive interface.

---

## 3. Project Objectives
- **Machine Learning Crop Recommendation**: Implement and deploy a legitimate, highly accurate multi-class Random Forest Classifier predicting the optimal crop based on seven key soil and environmental parameters ($N, P, K, \text{Temperature}, \text{Humidity}, \text{pH}, \text{Rainfall}$).
- **Automated Weather Monitoring**: Ingest live meteorological metrics (temperature, humidity, wind, dew point, rainfall probability) for 40+ Indian agricultural districts.
- **Deterministic Agro-DSS Bulletins**: Deliver stage-specific sowing readiness, irrigation schedules, fertilizer safety, and pesticide spraying feasibility windows.
- **Conversational Agricultural AI**: Provide empathetic, science-backed natural language explanations via Groq Cloud LLM with domain-specific expert fallback.
- **High-Fidelity Farmer UI**: Offer a responsive, glassmorphic dashboard with mobile Meghdoot slide-out drawer, interactive gauges, and farm zone management.

---

## 4. Technology Stack

### Frontend
- **Languages**: HTML5, CSS3, Vanilla JavaScript (ES6+)
- **Design Pattern**: Glassmorphism, CSS Grid, Responsive Flexbox, Custom CSS Properties
- **Visualization**: Animated semi-circular SVG Arc Gauge (Growth Analytics), Dynamic Gradient Spectrum Needle
- **Typography**: Google Fonts (*Plus Jakarta Sans*, *Open Sans*)

### Backend
- **Python Framework**: FastAPI (Asynchronous REST API, OpenAPI/Swagger docs)
- **ASGI Server**: Uvicorn
- **Node.js Environment**: Custom HTTP Server (`server.js`) acting as static asset host and reverse proxy
- **Serverless Layer**: Netlify Functions (`advisory.js`, `recommend-crop.js`, `agribot.js`, `login.js`, `signup.js`, `weather.js`)

### Machine Learning & Data Science
- **ML Algorithm**: Random Forest Classifier (`sklearn.ensemble.RandomForestClassifier`)
- **Data Manipulation & Analysis**: Pandas, NumPy
- **Model Evaluation**: Scikit-Learn Metrics (`accuracy_score`, `classification_report`, `confusion_matrix`)
- **Serialization**: Joblib (`joblib.dump`, `joblib.load`)

### Security & Storage
- **Authentication**: Salted Bcrypt encryption (`bcryptjs` / Python `bcrypt`)
- **Database**: Supabase PostgreSQL REST Client with local JSON caching fallback
- **Configuration**: `python-dotenv` for environment variable isolation

---

## 5. System Architecture

```
                                  +-------------------------------------------------------+
                                  |                 FARMER CLIENT UI                      |
                                  |   (agribot.html, index.html, login.html, signup.html) |
                                  +---------------------------+---------------------------+
                                                              |
                                                    HTTP / REST Requests
                                                              |
                                                              v
+-------------------------------------------------------------------------------------------------------------------------+
|                                              UNIFIED PROXY / DEV SERVER (server.js)                                     |
|  - Serves static assets (HTML, CSS, JS, Images) with correct MIME types                                                |
|  - Transparently proxies /api/* requests to FastAPI on Port 8000                                                        |
|  - Fallback execution via Netlify Serverless Functions if FastAPI is offline                                           |
+-------------------------------------------------------------+-----------------------------------------------------------+
                                                              |
                                             +----------------+----------------+
                                             |                                 |
                                             v                                 v
+-------------------------------------------------------------------------+   +-------------------------------------------+
|                   PYTHON FASTAPI BACKEND (:8000)                        |   |       NETLIFY FUNCTIONS (Serverless)      |
|                                                                         |   |                                           |
|  [Routers]                                                              |   |  - advisory.js   (Agro-DSS proxy)         |
|  ├── POST /api/recommend-crop  (Random Forest Crop Recommendation)      |   |  - recommend-crop.js (Inference runner)   |
|  ├── GET  /api/weather         (OpenWeather / 16 Indian Districts)      |   |  - agribot.js    (Groq AI / Rule fallback)|
|  ├── POST /api/advisory        (Deterministic Sowing/Water/Fertilizer)  |   |  - login.js      (Bcrypt user verify)     |
|  ├── POST /api/chat            (Contextual Groq LLaMA 3.3 Prompt Engine)|   |  - signup.js     (Bcrypt user register)   |
|  └── GET  /api/health          (System health & loaded modules)         |   |  - weather.js    (OWM proxy)              |
|                                                                         |   +---------------------+---------------------+
|  [Core Services]                                                        |                         |
|  ├── crop_recommender.py       (Loads .joblib model, validates inputs)  |                         |
|  ├── agronomy.py               (Crop phenology rules for 6 major crops) |                         |
|  ├── weather.py                (OpenWeatherMap client & district data)  |                         |
|  └── groq_ai.py                (LLaMA 3.3 agricultural reasoning)      |                         |
+--------------------+----------------------------------------------------+                         |
                     |                                                                              |
                     +--------------------------------------+---------------------------------------+
                                                            |
                                           +----------------+----------------+
                                           |                                 |
                                           v                                 v
                             +---------------------------+     +---------------------------+
                             |   TRAINED RANDOM FOREST   |     |    SUPABASE / LOCAL JSON  |
                             |       ML ARTIFACTS        |     |  - users table (bcrypt)   |
                             | - crop_recommendation_rf  |     |  - advisory_history       |
                             | - model_metrics.json      |     |  - contact_messages       |
                             +---------------------------+     +---------------------------+
```

---

## 6. Dataset Description
The model is trained on the benchmark Agricultural Crop Recommendation Dataset:
- **Total Records**: 2,200 samples
- **Missing Values**: 0 (Clean, non-null dataset)
- **Duplicate Records**: 0
- **Total Classes**: 22 crops, perfectly balanced with 100 samples each:
  - *Cereals*: Rice, Maize, Wheat
  - *Pulses/Legumes*: Chickpea, Kidney Beans, Pigeon Peas, Moth Beans, Mung Bean, Black Gram, Lentil
  - *Fruits/Horticulture*: Pomegranate, Banana, Mango, Grapes, Watermelon, Muskmelon, Apple, Orange, Papaya
  - *Plantation & Cash Crops*: Coconut, Cotton, Jute, Coffee

### Input Features:
| Feature | Scientific Meaning | Unit | Dataset Min | Dataset Max | Mean |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **N** | Ratio of Nitrogen content in soil | kg/ha | 0.0 | 140.0 | 50.55 |
| **P** | Ratio of Phosphorus content in soil | kg/ha | 5.0 | 145.0 | 53.36 |
| **K** | Ratio of Potassium content in soil | kg/ha | 5.0 | 205.0 | 48.15 |
| **temperature** | Ambient temperature | °C | 8.83 | 43.68 | 25.62 |
| **humidity** | Relative humidity | % | 14.26 | 99.98 | 71.48 |
| **ph** | Soil pH acidity / alkalinity | pH scale | 3.50 | 9.94 | 6.47 |
| **rainfall** | Precipitation accumulation | mm | 20.21 | 298.56 | 103.46 |

---

## 7. Random Forest Algorithm Explanation
**Random Forest** is an ensemble supervised learning algorithm based on bagging (Bootstrap Aggregation) and feature subspace randomization:

1. **Ensemble of Decision Trees**: Instead of relying on a single decision tree (which is prone to high variance and overfitting), Random Forest constructs an ensemble of $B = 100$ independent decision trees.
2. **Bootstrap Aggregation**: Each tree is trained on a bootstrap sample drawn with replacement from the original 1,760 training rows.
3. **Random Feature Subspace**: At each node split, only a random subset of features ($\sqrt{p} \approx \sqrt{7} \approx 3$ features) is considered to find the optimal split using the Gini Impurity criterion:
   $$Gini(t) = 1 - \sum_{i=1}^{C} p(i|t)^2$$
4. **Majority Voting**: For any new soil and weather test query $\mathbf{x}$, each tree $t_b$ casts a class vote. The ensemble output is determined by majority vote and normalized class probabilities:
   $$\hat{y} = \arg\max_{c} \frac{1}{B} \sum_{b=1}^{B} I(t_b(\mathbf{x}) = c)$$
5. **Why Random Forest is Ideal for Crop Recommendation**:
   - Handles non-linear thresholds and multi-modal distributions effectively.
   - Robust against outliers in rainfall and nutrient extremes.
   - Provides probability distribution scores enabling alternative crop suggestions.

---

## 8. ML Training Workflow & Actual Evaluation Results

The training pipeline is executed via `backend/train_model.py`:
- **Train-Test Split**: 80% Training (1,760 samples) and 20% Testing (440 samples) with stratification.
- **Hyperparameters**: `n_estimators=100`, `criterion='gini'`, `random_state=42`, `n_jobs=-1`.

### Actual Verified Evaluation Metrics (From `model_metrics.json`):
- **Training Set Accuracy**: **100.00%**
- **Testing Set Accuracy**: **99.55%** (438 out of 440 test samples correctly classified)
- **Macro Average F1-Score**: **0.9955 (99.55%)**
- **Weighted Average F1-Score**: **0.9955 (99.55%)**
- **Macro Average Precision**: **0.9957**
- **Macro Average Recall**: **0.9955**

### Feature Importances (Gini Importance):
1. **Rainfall**: **23.02%**
2. **Humidity**: **22.42%**
3. **Potassium (K)**: **17.54%**
4. **Phosphorus (P)**: **15.08%**
5. **Nitrogen (N)**: **9.64%**
6. **Temperature**: **7.24%**
7. **Soil pH**: **5.06%**

---

## 9. API Endpoint Details

### 1. Crop Recommendation Endpoint
- **URL**: `POST /api/recommend-crop`
- **Request Body (JSON)**:
  ```json
  {
    "N": 90.0,
    "P": 42.0,
    "K": 43.0,
    "temperature": 20.87,
    "humidity": 82.0,
    "ph": 6.5,
    "rainfall": 202.93
  }
  ```
- **Response (200 OK)**:
  ```json
  {
    "success": true,
    "recommended_crop": "rice",
    "crop_title": "Rice (Paddy)",
    "crop_icon": "🌾",
    "scientific_name": "Oryza sativa",
    "category": "Cereal / Kharif",
    "confidence_percent": 90.0,
    "ideal_soil": "Clayey, alluvial loam with high water-retention capacity.",
    "description": "Requires high humidity, abundant water, and warm temperatures during vegetative development.",
    "top_alternatives": [
      { "crop": "jute", "title": "Jute (Golden Fiber)", "icon": "🌾", "confidence_percent": 6.0 },
      { "crop": "maize", "title": "Maize (Corn)", "icon": "🌽", "confidence_percent": 2.0 }
    ],
    "input_features": { "N": 90.0, "P": 42.0, "K": 43.0, "temperature": 20.9, "humidity": 82.0, "ph": 6.5, "rainfall": 202.9 },
    "model_info": { "algorithm": "Random Forest Classifier", "test_accuracy": 99.55, "total_classes_supported": 22 }
  }
  ```

### 2. Other Core Endpoints
- `GET /api/health`: System health and status of ML model.
- `GET /api/weather?city=Vinukonda`: 7-day forecast and real-time weather metrics.
- `POST /api/advisory`: Evaluates crop, stage, soil, and returns deterministic recommendations.
- `POST /api/chat`: Context-aware agricultural assistant powered by Groq LLaMA 3.3.

---

## 10. Installation & Setup Instructions

### Prerequisites
- Python 3.10 to 3.14
- Node.js (v18+)

### Step 1: Environment Setup
Clone the repository and navigate into the project directory:
```powershell
cd "D:\AgriBot (2)\AgriBot"
```

Activate the virtual environment or install dependencies:
```powershell
.\.venv\Scripts\Activate.ps1
pip install -r backend/requirements.txt
```

### Step 2: Model Training (Already Pre-trained)
To re-train the Random Forest model and regenerate metrics at any time:
```powershell
.\.venv\Scripts\python.exe backend/train_model.py
```

### Step 3: Run Automated Test Suite
To verify all 11 test cases (Unit + ML + Endpoints):
```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -p "test_*.py" -v
```

---

## 11. Project Execution Instructions

### Option A: One-Click Windows Launch (Recommended)
Double-click `start.bat` or run in terminal:
```cmd
.\start.bat
```
This automatically launches:
1. **Python FastAPI Backend** on `http://localhost:8000` (Interactive Swagger docs: `http://localhost:8000/docs`)
2. **Node Web Application Server** on `http://localhost:3000`

Then open your browser at:
**[http://localhost:3000/agribot.html](http://localhost:3000/agribot.html)**

### Option B: Manual Service Startup
1. **Start FastAPI Backend**:
   ```powershell
   .\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
   ```
2. **Start Web Application**:
   ```bash
   node server.js
   ```

---

## 12. B.Tech CSE Minor Project Viva Guide & Key Q&A

**Q1: Why did you choose Random Forest over a single Decision Tree or Neural Network?**  
*Answer*: Decision trees have high variance and tend to overfit small agricultural datasets. Neural networks require significantly more data and lack interpretability. Random Forest uses bagging and feature subspace randomization, yielding lower variance, high generalization (99.55% test accuracy), and fast inference with no complex GPU requirements.

**Q2: What is the significance of the feature importance scores?**  
*Answer*: Rainfall (23.02%) and Humidity (22.42%) were found to be the most influential splitting features, reflecting that water availability is the primary limiting factor in Indian crop cultivation, followed by Potassium (17.54%) and Phosphorus (15.08%).

**Q3: How does AgriBot integrate AI and Machine Learning?**  
*Answer*: AgriBot uses a multi-tier hybrid architecture:
1. **Classical Machine Learning (Random Forest)**: For deterministic, numerical crop classification ($N, P, K, T, H, \text{pH}, R$).
2. **Deterministic Expert Rule Engine**: For immediate operational decisions (e.g. withholding Nitrogen before downpours).
3. **Generative AI (Groq LLaMA 3.3)**: For conversational natural language explanations and interactive farmer Q&A.

---

## 13. License & Academic Attribution
Developed as an academic Precision Agriculture & Decision Support System (Agro-DSS).  
Compliant with ICAR & IMD Meghdoot agro-meteorological advisory principles.
#   A g r i B o t  
 