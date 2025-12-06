"""
Risk Detection Model
Predicts probability of safety car, DNF, rain effects, and mechanical failures
"""
import pandas as pd
import numpy as np
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score
import joblib
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.models import get_session, Race, RaceResult, WeatherSnapshot, Track
import config

class RiskDetector:
    """Detects various race risks"""
    
    def __init__(self):
        self.models = {
            'safety_car': None,
            'dnf': None,
            'rain_risk': None,
            'mechanical_failure': None
        }
        self.scalers = {}
        self.label_encoders = {}
    
    def prepare_safety_car_data(self, session):
        """Prepare data for safety car prediction"""
        # Note: FastF1/Ergast don't directly provide safety car data
        # We'll use proxy indicators: crashes, weather, track type
        query = session.query(
            Race.id,
            Race.year,
            Track.name.label('track_name'),
            Track.track_type,
            WeatherSnapshot.rainfall,
            WeatherSnapshot.air_temperature,
            WeatherSnapshot.track_temperature
        ).join(
            Track, Race.track_id == Track.id
        ).outerjoin(
            WeatherSnapshot, Race.id == WeatherSnapshot.race_id
        )
        
        df = pd.read_sql(query.statement, session.bind)
        
        # Count DNFs as proxy for incidents (safety car likely)
        dnf_query = session.query(
            Race.id,
            RaceResult.status
        ).join(
            RaceResult, Race.id == RaceResult.race_id
        )
        
        dnf_df = pd.read_sql(dnf_query.statement, session.bind)
        dnf_counts = dnf_df[dnf_df['status'].str.contains('DNF|DSQ|Accident', case=False, na=False)].groupby('id').size()
        
        df['dnf_count'] = df['id'].map(dnf_counts).fillna(0)
        df['safety_car_probability'] = (df['dnf_count'] > 0).astype(int)  # Binary: safety car likely if DNFs
        
        return df
    
    def prepare_dnf_data(self, session):
        """Prepare data for DNF prediction"""
        query = session.query(
            RaceResult.driver_id,
            RaceResult.status,
            Race.year,
            Race.round_number,
            Track.name.label('track_name'),
            Track.track_type,
            WeatherSnapshot.rainfall,
            WeatherSnapshot.track_temperature
        ).join(
            Race, RaceResult.race_id == Race.id
        ).join(
            Track, Race.track_id == Track.id
        ).outerjoin(
            WeatherSnapshot, Race.id == WeatherSnapshot.race_id
        )
        
        df = pd.read_sql(query.statement, session.bind)
        df['is_dnf'] = df['status'].str.contains('DNF|DSQ|Accident|Collision', case=False, na=False).astype(int)
        
        return df
    
    def prepare_rain_risk_data(self, session):
        """Prepare data for rain risk prediction"""
        query = session.query(
            WeatherSnapshot.rainfall,
            WeatherSnapshot.humidity,
            WeatherSnapshot.air_temperature,
            WeatherSnapshot.pressure,
            Track.name.label('track_name'),
            Race.year
        ).join(
            Race, WeatherSnapshot.race_id == Race.id
        ).join(
            Track, WeatherSnapshot.track_id == Track.id
        )
        
        df = pd.read_sql(query.statement, session.bind)
        df['has_rain'] = (df['rainfall'] > 0).astype(int)
        df['rain_risk'] = (df['rainfall'] > 0.5).astype(int)  # Significant rain
        
        return df
    
    def train_safety_car_model(self, session):
        """Train safety car prediction model"""
        df = self.prepare_safety_car_data(session)
        
        if len(df) < 10:
            print("Insufficient data for safety car model")
            return
        
        # Features
        feature_cols = ['year', 'rainfall', 'air_temperature', 'track_temperature', 'dnf_count']
        categorical_cols = ['track_name', 'track_type']
        
        # Encode categoricals
        for col in categorical_cols:
            if col in df.columns:
                le = LabelEncoder()
                df[col + '_encoded'] = le.fit_transform(df[col].astype(str).fillna('unknown'))
                self.label_encoders[f'safety_car_{col}'] = le
                feature_cols.append(col + '_encoded')
        
        X = df[feature_cols].fillna(0)
        y = df['safety_car_probability']
        
        # Train model
        model = GradientBoostingClassifier(
            n_estimators=100,
            max_depth=5,
            random_state=config.RANDOM_STATE
        )
        
        model.fit(X, y)
        self.models['safety_car'] = model
        
        # Evaluate
        y_pred = model.predict(X)
        y_pred_proba = model.predict_proba(X)[:, 1]
        
        print("\nSafety Car Model Performance:")
        print(classification_report(y, y_pred))
        if len(np.unique(y)) > 1:
            print(f"AUC-ROC: {roc_auc_score(y, y_pred_proba):.3f}")
    
    def train_dnf_model(self, session):
        """Train DNF prediction model"""
        df = self.prepare_dnf_data(session)
        
        if len(df) < 10:
            print("Insufficient data for DNF model")
            return
        
        # Features
        feature_cols = ['year', 'round_number', 'rainfall', 'track_temperature']
        categorical_cols = ['track_name', 'track_type']
        
        # Encode categoricals
        for col in categorical_cols:
            if col in df.columns:
                le = LabelEncoder()
                df[col + '_encoded'] = le.fit_transform(df[col].astype(str).fillna('unknown'))
                self.label_encoders[f'dnf_{col}'] = le
                feature_cols.append(col + '_encoded')
        
        X = df[feature_cols].fillna(0)
        y = df['is_dnf']
        
        # Train model
        model = GradientBoostingClassifier(
            n_estimators=100,
            max_depth=5,
            random_state=config.RANDOM_STATE
        )
        
        model.fit(X, y)
        self.models['dnf'] = model
        
        # Evaluate
        y_pred = model.predict(X)
        y_pred_proba = model.predict_proba(X)[:, 1]
        
        print("\nDNF Model Performance:")
        print(classification_report(y, y_pred))
        if len(np.unique(y)) > 1:
            print(f"AUC-ROC: {roc_auc_score(y, y_pred_proba):.3f}")
    
    def train_rain_risk_model(self, session):
        """Train rain risk prediction model"""
        df = self.prepare_rain_risk_data(session)
        
        if len(df) < 10:
            print("Insufficient data for rain risk model")
            return
        
        # Features
        feature_cols = ['humidity', 'air_temperature', 'pressure', 'year']
        categorical_cols = ['track_name']
        
        # Encode categoricals
        for col in categorical_cols:
            if col in df.columns:
                le = LabelEncoder()
                df[col + '_encoded'] = le.fit_transform(df[col].astype(str).fillna('unknown'))
                self.label_encoders[f'rain_{col}'] = le
                feature_cols.append(col + '_encoded')
        
        X = df[feature_cols].fillna(0)
        y = df['rain_risk']
        
        # Train model
        model = GradientBoostingClassifier(
            n_estimators=100,
            max_depth=5,
            random_state=config.RANDOM_STATE
        )
        
        model.fit(X, y)
        self.models['rain_risk'] = model
        
        # Evaluate
        y_pred = model.predict(X)
        y_pred_proba = model.predict_proba(X)[:, 1]
        
        print("\nRain Risk Model Performance:")
        print(classification_report(y, y_pred))
        if len(np.unique(y)) > 1:
            print(f"AUC-ROC: {roc_auc_score(y, y_pred_proba):.3f}")
    
    def train_all(self, session):
        """Train all risk models"""
        print("Training Risk Detection Models...")
        self.train_safety_car_model(session)
        self.train_dnf_model(session)
        self.train_rain_risk_model(session)
        print("Risk model training complete")
    
    def predict_risks(self, track_name, year=2023, rainfall=0, humidity=50,
                     air_temperature=25, track_temperature=35, pressure=1013):
        """Predict all risks for given conditions"""
        risks = {}
        
        # Safety car risk
        if self.models['safety_car']:
            features = np.array([[
                year,
                rainfall,
                air_temperature,
                track_temperature,
                0,  # dnf_count (unknown)
                self.label_encoders.get('safety_car_track_name', LabelEncoder()).transform([track_name])[0] if 'safety_car_track_name' in self.label_encoders else 0,
                self.label_encoders.get('safety_car_track_type', LabelEncoder()).transform(['permanent'])[0] if 'safety_car_track_type' in self.label_encoders else 0
            ]])
            risks['safety_car'] = float(self.models['safety_car'].predict_proba(features)[0, 1])
        else:
            # Default based on heuristics
            risks['safety_car'] = 0.15 if rainfall > 0 else 0.10
        
        # DNF risk
        if self.models['dnf']:
            features = np.array([[
                year,
                10,  # round_number (placeholder)
                rainfall,
                track_temperature,
                self.label_encoders.get('dnf_track_name', LabelEncoder()).transform([track_name])[0] if 'dnf_track_name' in self.label_encoders else 0,
                self.label_encoders.get('dnf_track_type', LabelEncoder()).transform(['permanent'])[0] if 'dnf_track_type' in self.label_encoders else 0
            ]])
            risks['dnf'] = float(self.models['dnf'].predict_proba(features)[0, 1])
        else:
            risks['dnf'] = 0.08 if rainfall > 0 else 0.05
        
        # Rain risk
        if self.models['rain_risk']:
            features = np.array([[
                humidity,
                air_temperature,
                pressure,
                year,
                self.label_encoders.get('rain_track_name', LabelEncoder()).transform([track_name])[0] if 'rain_track_name' in self.label_encoders else 0
            ]])
            risks['rain_risk'] = float(self.models['rain_risk'].predict_proba(features)[0, 1])
        else:
            risks['rain_risk'] = 0.3 if humidity > 70 else 0.1
        
        # Mechanical failure (simplified - based on historical averages)
        risks['mechanical_failure'] = 0.05  # 5% baseline
        
        return risks
    
    def save(self, filepath):
        """Save models"""
        model_data = {
            'models': self.models,
            'label_encoders': self.label_encoders
        }
        joblib.dump(model_data, filepath)
        print(f"Risk detection models saved to {filepath}")
    
    def load(self, filepath):
        """Load models"""
        model_data = joblib.load(filepath)
        self.models = model_data['models']
        self.label_encoders = model_data['label_encoders']
        print(f"Risk detection models loaded from {filepath}")

def train_risk_models():
    """Train all risk detection models"""
    print("Training Risk Detection Models...")
    session = get_session()
    detector = RiskDetector()
    
    try:
        detector.train_all(session)
        model_path = config.MODELS_DIR / 'risk_detector.pkl'
        detector.save(str(model_path))
        return detector
    finally:
        session.close()

if __name__ == "__main__":
    train_risk_models()

