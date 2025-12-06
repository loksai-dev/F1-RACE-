"""
Race Time Prediction Model
Predicts lap times based on tyre compound, stint length, driver, track, and weather
"""
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score, KFold
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import xgboost as xgb
import lightgbm as lgb
import joblib
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.models import get_session, RaceResult, TelemetryData, TyreStint, WeatherSnapshot, Driver, Track, Race
import config

class RaceTimePredictor:
    """Predicts race lap times using ML models"""
    
    def __init__(self, model_type='xgboost'):
        """
        Initialize predictor
        
        Args:
            model_type: 'xgboost', 'lightgbm', 'gradient_boosting', or 'random_forest'
        """
        self.model_type = model_type
        self.model = None
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.feature_names = []
        
    def prepare_features(self, session):
        """Prepare feature dataset from database"""
        # Query data
        query = session.query(
            TelemetryData.lap_time,
            TelemetryData.lap_number,
            TyreStint.compound,
            TyreStint.stint_length,
            Driver.name.label('driver_name'),
            Driver.team,
            Track.name.label('track_name'),
            Track.track_type,
            WeatherSnapshot.air_temperature,
            WeatherSnapshot.track_temperature,
            WeatherSnapshot.rainfall
        ).join(
            Driver, TelemetryData.driver_id == Driver.id
        ).join(
            Race, TelemetryData.race_id == Race.id
        ).join(
            Track, Race.track_id == Track.id
        ).outerjoin(
            WeatherSnapshot, Race.id == WeatherSnapshot.race_id
        ).outerjoin(
            TyreStint, (Race.id == TyreStint.race_id) & 
                       (Driver.id == TyreStint.driver_id) &
                       (TelemetryData.lap_number >= TyreStint.stint_start_lap) &
                       (TelemetryData.lap_number <= TyreStint.stint_end_lap)
        ).filter(
            TelemetryData.lap_time.isnot(None),
            TelemetryData.lap_time > 0
        )
        
        df = pd.read_sql(query.statement, session.bind)
        
        # Clean data
        df = df.dropna(subset=['lap_time'])
        df = df[df['lap_time'] > 50]  # Remove unrealistic lap times (< 50 seconds)
        df = df[df['lap_time'] < 300]  # Remove unrealistic lap times (> 5 minutes)
        
        # Encode categorical variables
        categorical_cols = ['compound', 'driver_name', 'team', 'track_name', 'track_type']
        for col in categorical_cols:
            if col in df.columns:
                le = LabelEncoder()
                df[col + '_encoded'] = le.fit_transform(df[col].astype(str).fillna('unknown'))
                self.label_encoders[col] = le
        
        # Feature engineering
        df['stint_progress'] = df['lap_number'] / df['stint_length'].fillna(1)
        df['is_rain'] = (df['rainfall'] > 0).astype(int)
        df['temp_diff'] = df['track_temperature'] - df['air_temperature']
        
        # Select features
        feature_cols = [
            'lap_number', 'stint_length', 'stint_progress',
            'air_temperature', 'track_temperature', 'temp_diff', 'rainfall', 'is_rain',
            'compound_encoded', 'driver_name_encoded', 'team_encoded', 
            'track_name_encoded', 'track_type_encoded'
        ]
        
        # Filter to available columns
        available_features = [col for col in feature_cols if col in df.columns]
        
        X = df[available_features].fillna(0)
        y = df['lap_time']
        
        self.feature_names = available_features
        
        return X, y, df
    
    def train(self, X, y):
        """Train the model"""
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=config.TEST_SIZE, random_state=config.RANDOM_STATE
        )
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Initialize model
        if self.model_type == 'xgboost':
            self.model = xgb.XGBRegressor(
                n_estimators=config.RACE_TIME_MODEL_PARAMS['n_estimators'],
                max_depth=config.RACE_TIME_MODEL_PARAMS['max_depth'],
                learning_rate=config.RACE_TIME_MODEL_PARAMS['learning_rate'],
                random_state=config.RANDOM_STATE,
                n_jobs=-1
            )
            self.model.fit(X_train, y_train)  # XGBoost doesn't need scaling
            X_train_fit = X_train
            X_test_fit = X_test
        elif self.model_type == 'lightgbm':
            self.model = lgb.LGBMRegressor(
                n_estimators=config.RACE_TIME_MODEL_PARAMS['n_estimators'],
                max_depth=config.RACE_TIME_MODEL_PARAMS['max_depth'],
                learning_rate=config.RACE_TIME_MODEL_PARAMS['learning_rate'],
                random_state=config.RANDOM_STATE,
                n_jobs=-1,
                verbose=-1
            )
            self.model.fit(X_train, y_train)
            X_train_fit = X_train
            X_test_fit = X_test
        elif self.model_type == 'gradient_boosting':
            self.model = GradientBoostingRegressor(
                n_estimators=config.RACE_TIME_MODEL_PARAMS['n_estimators'],
                max_depth=config.RACE_TIME_MODEL_PARAMS['max_depth'],
                learning_rate=config.RACE_TIME_MODEL_PARAMS['learning_rate'],
                random_state=config.RANDOM_STATE
            )
            self.model.fit(X_train_scaled, y_train)
            X_train_fit = X_train_scaled
            X_test_fit = X_test_scaled
        else:  # random_forest
            self.model = RandomForestRegressor(
                n_estimators=200,
                max_depth=15,
                random_state=config.RANDOM_STATE,
                n_jobs=-1
            )
            self.model.fit(X_train_scaled, y_train)
            X_train_fit = X_train_scaled
            X_test_fit = X_test_scaled
        
        # Evaluate
        train_pred = self.model.predict(X_train_fit)
        test_pred = self.model.predict(X_test_fit)
        
        train_rmse = np.sqrt(mean_squared_error(y_train, train_pred))
        test_rmse = np.sqrt(mean_squared_error(y_test, test_pred))
        train_mae = mean_absolute_error(y_train, train_pred)
        test_mae = mean_absolute_error(y_test, test_pred)
        train_r2 = r2_score(y_train, train_pred)
        test_r2 = r2_score(y_test, test_pred)
        
        print(f"\n{self.model_type.upper()} Model Performance:")
        print(f"Train RMSE: {train_rmse:.3f}s, MAE: {train_mae:.3f}s, R²: {train_r2:.3f}")
        print(f"Test RMSE: {test_rmse:.3f}s, MAE: {test_mae:.3f}s, R²: {test_r2:.3f}")
        
        return {
            'train_rmse': train_rmse,
            'test_rmse': test_rmse,
            'train_mae': train_mae,
            'test_mae': test_mae,
            'train_r2': train_r2,
            'test_r2': test_r2
        }
    
    def predict(self, features_dict):
        """
        Predict lap time for given features
        
        Args:
            features_dict: Dictionary with features:
                - driver_name: str
                - track_name: str
                - compound: str (SOFT, MEDIUM, HARD, etc.)
                - lap_number: int
                - stint_length: int
                - air_temperature: float
                - track_temperature: float
                - rainfall: float
                - team: str (optional)
                - track_type: str (optional)
        """
        if self.model is None:
            raise ValueError("Model not trained. Call train() first.")
        
        # Prepare feature vector
        feature_vector = np.zeros(len(self.feature_names))
        
        for i, feature_name in enumerate(self.feature_names):
            if feature_name == 'lap_number':
                feature_vector[i] = features_dict.get('lap_number', 1)
            elif feature_name == 'stint_length':
                feature_vector[i] = features_dict.get('stint_length', 20)
            elif feature_name == 'stint_progress':
                lap_num = features_dict.get('lap_number', 1)
                stint_len = features_dict.get('stint_length', 20)
                feature_vector[i] = lap_num / max(stint_len, 1)
            elif feature_name == 'air_temperature':
                feature_vector[i] = features_dict.get('air_temperature', 25)
            elif feature_name == 'track_temperature':
                feature_vector[i] = features_dict.get('track_temperature', 35)
            elif feature_name == 'temp_diff':
                air_temp = features_dict.get('air_temperature', 25)
                track_temp = features_dict.get('track_temperature', 35)
                feature_vector[i] = track_temp - air_temp
            elif feature_name == 'rainfall':
                feature_vector[i] = features_dict.get('rainfall', 0)
            elif feature_name == 'is_rain':
                feature_vector[i] = 1 if features_dict.get('rainfall', 0) > 0 else 0
            elif feature_name.endswith('_encoded'):
                base_name = feature_name.replace('_encoded', '')
                if base_name in self.label_encoders:
                    value = features_dict.get(base_name, 'unknown')
                    try:
                        feature_vector[i] = self.label_encoders[base_name].transform([str(value)])[0]
                    except:
                        feature_vector[i] = 0
        
        # Scale if needed
        if self.model_type in ['gradient_boosting', 'random_forest']:
            feature_vector = self.scaler.transform([feature_vector])[0]
        
        # Predict
        prediction = self.model.predict([feature_vector])[0]
        
        # Calculate confidence (simplified - using prediction interval estimate)
        # In production, use proper prediction intervals
        confidence = 0.85  # Placeholder
        
        return {
            'predicted_lap_time': float(prediction),
            'confidence': confidence,
            'confidence_interval_lower': float(prediction * 0.95),
            'confidence_interval_upper': float(prediction * 1.05)
        }
    
    def cross_validate(self, X, y, cv_folds=5):
        """Perform cross-validation"""
        kf = KFold(n_splits=cv_folds, shuffle=True, random_state=config.RANDOM_STATE)
        
        if self.model_type in ['xgboost', 'lightgbm']:
            model = self.model.__class__(**self.model.get_params())
            scores = cross_val_score(model, X, y, cv=kf, scoring='neg_mean_squared_error', n_jobs=-1)
        else:
            X_scaled = self.scaler.fit_transform(X)
            model = self.model.__class__(**self.model.get_params())
            scores = cross_val_score(model, X_scaled, y, cv=kf, scoring='neg_mean_squared_error', n_jobs=-1)
        
        rmse_scores = np.sqrt(-scores)
        return {
            'mean_rmse': rmse_scores.mean(),
            'std_rmse': rmse_scores.std(),
            'scores': rmse_scores.tolist()
        }
    
    def save(self, filepath):
        """Save model to file"""
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'label_encoders': self.label_encoders,
            'feature_names': self.feature_names,
            'model_type': self.model_type
        }
        joblib.dump(model_data, filepath)
        print(f"Model saved to {filepath}")
    
    def load(self, filepath):
        """Load model from file"""
        model_data = joblib.load(filepath)
        self.model = model_data['model']
        self.scaler = model_data['scaler']
        self.label_encoders = model_data['label_encoders']
        self.feature_names = model_data['feature_names']
        self.model_type = model_data['model_type']
        print(f"Model loaded from {filepath}")

def train_race_time_model():
    """Train race time prediction model"""
    print("Training Race Time Prediction Model...")
    
    session = get_session()
    predictor = RaceTimePredictor(model_type='xgboost')
    
    try:
        X, y, df = predictor.prepare_features(session)
        print(f"Prepared dataset: {len(X)} samples, {len(X.columns)} features")
        
        # Train model
        metrics = predictor.train(X, y)
        
        # Cross-validation
        print("\nPerforming cross-validation...")
        cv_results = predictor.cross_validate(X, y, cv_folds=config.CROSS_VALIDATION_FOLDS)
        print(f"CV RMSE: {cv_results['mean_rmse']:.3f} ± {cv_results['std_rmse']:.3f}")
        
        # Save model
        model_path = config.MODELS_DIR / 'race_time_predictor.pkl'
        predictor.save(str(model_path))
        
        return predictor, metrics, cv_results
        
    finally:
        session.close()

if __name__ == "__main__":
    train_race_time_model()

