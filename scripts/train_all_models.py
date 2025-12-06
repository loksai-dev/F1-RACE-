"""
Script to train all ML models
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ml_models.race_time_predictor import train_race_time_model
from ml_models.tyre_degradation import train_tyre_degradation_model
from ml_models.risk_detector import train_risk_models
from database.models import init_db

def main():
    """Train all models"""
    print("=" * 60)
    print("Training All ML Models")
    print("=" * 60)
    
    # Initialize database
    print("\n1. Initializing database...")
    init_db()
    
    # Train race time model
    print("\n2. Training Race Time Prediction Model...")
    try:
        train_race_time_model()
    except Exception as e:
        print(f"Error training race time model: {e}")
    
    # Train tyre degradation model
    print("\n3. Training Tyre Degradation Model...")
    try:
        train_tyre_degradation_model()
    except Exception as e:
        print(f"Error training tyre degradation model: {e}")
    
    # Train risk detection models
    print("\n4. Training Risk Detection Models...")
    try:
        train_risk_models()
    except Exception as e:
        print(f"Error training risk models: {e}")
    
    print("\n" + "=" * 60)
    print("Model Training Complete!")
    print("=" * 60)

if __name__ == "__main__":
    main()

