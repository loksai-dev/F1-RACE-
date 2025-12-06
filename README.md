# 🏎️ F1 Race Performance & Strategy AI Analyzer

A comprehensive AI-powered system for predicting F1 race performance, optimizing pit stop strategies, and providing real-time strategy recommendations using machine learning and OpenAI's GPT models.

## 📋 Table of Contents

- [Features](#features)
- [Architecture](#architecture)
- [Installation](#installation)
- [Usage](#usage)
- [Project Structure](#project-structure)
- [API Documentation](#api-documentation)
- [Deployment](#deployment)
- [Evaluation Metrics](#evaluation-metrics)
- [Contributing](#contributing)
- [License](#license)

## ✨ Features

### 1. **Race Time Prediction Model**
- Predicts lap times based on:
  - Tyre compound (SOFT, MEDIUM, HARD, INTERMEDIATE, WET)
  - Stint length and lap number
  - Driver and team performance
  - Track characteristics
  - Weather conditions
- Provides confidence intervals for predictions

### 2. **Tyre Degradation Model**
- Estimates tyre degradation curves using regression and smoothing
- Predicts degradation rates for different compounds
- Visualizes degradation over stint length

### 3. **Pit Strategy Optimizer**
- Optimizes pit stop strategies including:
  - First pit lap
  - Compound order
  - Stint lengths
  - Undercut/overcut advantages
- Supports 1-stop, 2-stop, and 3-stop strategies

### 4. **Risk Detection Model**
- Predicts probability of:
  - Safety car deployment
  - DNF (Did Not Finish)
  - Rain risk effects
  - Mechanical failures

### 5. **AI Strategy Chatbot**
- Natural language interface using OpenAI GPT
- Answers questions like:
  - "What is the best tyre for Verstappen in Suzuka if rain probability is 40%?"
  - "Simulate Leclerc with a 2-stop strategy."
  - "Predict lap times for Hamilton on soft tyres"

### 6. **Streamlit Dashboard**
- Interactive web interface
- Real-time predictions and visualizations
- Strategy recommendations
- Data explorer

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Streamlit Dashboard                       │
│              (User Interface & Visualizations)                │
└──────────────────────┬──────────────────────────────────────┘
                       │
        ┌──────────────┼──────────────┐
        │              │              │
┌───────▼──────┐ ┌─────▼──────┐ ┌───▼──────────┐
│   ML Models  │ │ OpenAI LLM │ │   Database   │
│              │ │  Chatbot   │ │   (SQLite/   │
│ - Race Time  │ │            │ │  PostgreSQL) │
│ - Tyre Deg.  │ │            │ │              │
│ - Strategy   │ │            │ │ - Drivers    │
│ - Risk       │ │            │ │ - Races      │
└──────┬───────┘ └─────┬──────┘ │ - Telemetry  │
       │               │        │ - Weather    │
       └───────┬───────┘        └──────┬───────┘
               │                       │
        ┌──────▼───────────────────────▼──────┐
        │      Data Collection Layer            │
        │  - FastF1 API                        │
        │  - Ergast API                        │
        │  - Weather APIs                      │
        └──────────────────────────────────────┘
```

## 🚀 Installation

### Prerequisites

- Python 3.10+
- OpenAI API key (or Skylark API key)
- Internet connection for data collection

### Step 1: Clone the Repository

```bash
git clone <repository-url>
cd F1
```

### Step 2: Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment

Create a `.env` file:

```bash
OPENAI_API_KEY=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
DATABASE_URL=sqlite:///f1_race_data.db
FASTF1_CACHE_DIR=./cache
```

### Step 5: Initialize Database

```bash
python -c "from database.models import init_db; init_db()"
```

## 📖 Usage

### Data Collection

Collect F1 data from various sources:

```bash
# Collect from Ergast API (historical data)
python scripts/collect_data.py --source ergast --year 2023

# Collect from FastF1 (detailed telemetry)
python scripts/collect_data.py --source fastf1 --year 2023 --rounds 1 5

# Collect from all sources
python scripts/collect_data.py --source all --year 2023
```

### Training Models

Train all ML models:

```bash
python scripts/train_all_models.py
```

Or train individually:

```bash
# Race time prediction
python -m ml_models.race_time_predictor

# Tyre degradation
python -m ml_models.tyre_degradation

# Risk detection
python -m ml_models.risk_detector
```

### Running the Streamlit Dashboard

```bash
streamlit run streamlit_app.py
```

Access the dashboard at `http://localhost:8501`

### Running the React Frontend

```bash
cd frontend
npm install
npm run dev
```

Access the React app at `http://localhost:3000`

**Note**: Make sure the Flask API is running on port 5000 for full functionality.

### Running the API Server

```bash
cd api
python app.py
```

API will be available at `http://localhost:5000`

### Using the Chatbot

```bash
python -m llm_integration.openai_chatbot
```

## 📁 Project Structure

```
F1/
├── config.py                 # Configuration settings
├── requirements.txt          # Python dependencies
├── Dockerfile               # Docker configuration
├── docker-compose.yml       # Docker Compose setup
├── streamlit_app.py         # Streamlit dashboard
│
├── database/
│   ├── models.py            # SQLAlchemy database models
│   └── __init__.py
│
├── data_collection/
│   ├── fastf1_collector.py  # FastF1 data collection
│   ├── ergast_collector.py  # Ergast API collection
│   └── __init__.py
│
├── ml_models/
│   ├── race_time_predictor.py    # Race time prediction
│   ├── tyre_degradation.py       # Tyre degradation model
│   ├── pit_strategy_optimizer.py # Strategy optimizer
│   ├── risk_detector.py          # Risk detection
│   └── __init__.py
│
├── llm_integration/
│   ├── openai_chatbot.py    # OpenAI chatbot
│   └── __init__.py
│
├── evaluation/
│   ├── metrics.py           # Evaluation metrics
│   └── __init__.py
│
├── api/
│   └── app.py               # Flask API
│
├── scripts/
│   ├── train_all_models.py  # Train all models
│   └── collect_data.py      # Data collection script
│
├── data/                     # Data directory
├── cache/                    # FastF1 cache
├── models/                   # Trained models
└── logs/                     # Log files
```

## 🔌 API Documentation

### Endpoints

#### Health Check
```
GET /health
```

#### Predict Lap Time
```
POST /api/predict/lap-time
Body: {
  "driver_name": "VER",
  "track_name": "Monaco",
  "compound": "SOFT",
  "lap_number": 10,
  "stint_length": 20,
  "air_temperature": 25,
  "track_temperature": 35,
  "rainfall": 0
}
```

#### Optimize Strategy
```
POST /api/optimize/strategy
Body: {
  "driver_name": "VER",
  "track_name": "Monaco",
  "total_laps": 58,
  "available_compounds": ["SOFT", "MEDIUM", "HARD"],
  "track_temperature": 35,
  "rainfall": 0
}
```

#### Predict Risks
```
POST /api/predict/risks
Body: {
  "track_name": "Monaco",
  "year": 2023,
  "rainfall": 0,
  "humidity": 50,
  "air_temperature": 25,
  "track_temperature": 35,
  "pressure": 1013
}
```

## 🐳 Deployment

### Docker Deployment

```bash
# Build image
docker build -t f1-analyzer .

# Run container
docker run -p 8501:8501 -e OPENAI_API_KEY=your_key f1-analyzer

# Or use Docker Compose
docker-compose up -d
```

### Cloud Deployment (Render/Railway/AWS)

1. **Render/Railway**: Connect GitHub repository and deploy
2. **AWS**: Use Elastic Beanstalk or ECS
3. Set environment variables in platform settings
4. Deploy using Docker or directly with Python

### Cron Schedule for Data Updates

Add to crontab:

```bash
# Update race data daily at 2 AM
0 2 * * * cd /path/to/F1 && python scripts/collect_data.py --source all --year 2023
```

## 📊 Evaluation Metrics

Models are evaluated using:

- **RMSE** (Root Mean Squared Error)
- **MAE** (Mean Absolute Error)
- **MAPE** (Mean Absolute Percentage Error)
- **R² Score** (Coefficient of Determination)
- **Cross-Validation** (5-fold)

Run evaluation:

```bash
python -m evaluation.metrics
```

## 🎓 Project Report

A comprehensive project report is available covering:

- Abstract
- Introduction
- Literature Review
- Methodology
- Results & Analysis
- Limitations
- Future Scope
- Conclusion
- References

## 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📝 License

This project is licensed under the MIT License.

## 🙏 Acknowledgments

- FastF1 library for F1 data
- Ergast API for historical F1 data
- OpenAI for GPT models
- Streamlit for the dashboard framework

## 📧 Contact

For questions or support, please open an issue on GitHub.

---

**Built with ❤️ for F1 fans and data scientists**

