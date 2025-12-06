"""
Configuration file for F1 Race Performance & Strategy AI Analyzer
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Project paths
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
CACHE_DIR = BASE_DIR / "cache"
MODELS_DIR = BASE_DIR / "models"
LOGS_DIR = BASE_DIR / "logs"

# Create directories if they don't exist
for dir_path in [DATA_DIR, CACHE_DIR, MODELS_DIR, LOGS_DIR]:
    dir_path.mkdir(exist_ok=True)

# API Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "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")
OPENAI_MODEL = "gpt-4"  # or "gpt-3.5-turbo" for faster/cheaper

# Database Configuration
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///f1_race_data.db")

# FastF1 Configuration
FASTF1_CACHE_DIR = os.getenv("FASTF1_CACHE_DIR", str(CACHE_DIR))
FASTF1_CACHE_ENABLED = True

# Ergast API
ERGAST_API_URL = os.getenv("ERGAST_API_URL", "http://ergast.com/api/f1")

# ML Model Configuration
RANDOM_STATE = 42
TEST_SIZE = 0.2
CROSS_VALIDATION_FOLDS = 5

# Model hyperparameters
RACE_TIME_MODEL_PARAMS = {
    "n_estimators": 200,
    "max_depth": 10,
    "learning_rate": 0.1,
    "random_state": RANDOM_STATE
}

TYRE_DEGRADATION_MODEL_PARAMS = {
    "n_estimators": 150,
    "max_depth": 8,
    "learning_rate": 0.15,
    "random_state": RANDOM_STATE
}

# Evaluation Metrics
METRICS = ["rmse", "mae", "mape", "r2_score"]

# Streamlit Configuration
STREAMLIT_TITLE = "F1 Race Performance & Strategy AI Analyzer"
STREAMLIT_PAGE_ICON = "🏎️"

