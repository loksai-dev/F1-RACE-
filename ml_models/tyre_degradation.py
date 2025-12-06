"""
Tyre Degradation Model
Estimates tyre degradation curves using regression and smoothing
"""
import pandas as pd
import numpy as np
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
from scipy import interpolate
from scipy.optimize import curve_fit
import joblib
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.models import get_session, TyreStint, TelemetryData, Driver, Race, Track, WeatherSnapshot
import config

class TyreDegradationModel:
    """Models tyre degradation over stint length"""
    
    def __init__(self):
        self.models = {}  # One model per compound
        self.scalers = {}
        self.label_encoders = {}
        
    def prepare_data(self, session):
        """Prepare degradation data from database"""
        # Get tyre stint data with lap times
        query = session.query(
            TyreStint.compound,
            TyreStint.stint_length,
            TyreStint.degradation_rate,
            TyreStint.average_lap_time,
            Driver.name.label('driver_name'),
            Track.name.label('track_name'),
            Track.track_type,
            WeatherSnapshot.track_temperature,
            WeatherSnapshot.rainfall
        ).join(
            Driver, TyreStint.driver_id == Driver.id
        ).join(
            Race, TyreStint.race_id == Race.id
        ).join(
            Track, Race.track_id == Track.id
        ).outerjoin(
            WeatherSnapshot, Race.id == WeatherSnapshot.race_id
        ).filter(
            TyreStint.stint_length > 0,
            TyreStint.average_lap_time.isnot(None)
        )
        
        df = pd.read_sql(query.statement, session.bind)
        df = df.dropna(subset=['compound', 'stint_length', 'average_lap_time'])
        
        # Get detailed lap-by-lap data for degradation curves
        detailed_query = session.query(
            TelemetryData.lap_number,
            TelemetryData.lap_time,
            TyreStint.compound,
            TyreStint.stint_start_lap,
            TyreStint.stint_end_lap,
            Driver.name.label('driver_name'),
            Track.name.label('track_name'),
            WeatherSnapshot.track_temperature
        ).join(
            Driver, TelemetryData.driver_id == Driver.id
        ).join(
            Race, TelemetryData.race_id == Race.id
        ).join(
            Track, Race.track_id == Track.id
        ).outerjoin(
            TyreStint, (Race.id == TyreStint.race_id) &
                       (Driver.id == TyreStint.driver_id) &
                       (TelemetryData.lap_number >= TyreStint.stint_start_lap) &
                       (TelemetryData.lap_number <= TyreStint.stint_end_lap)
        ).outerjoin(
            WeatherSnapshot, Race.id == WeatherSnapshot.race_id
        ).filter(
            TelemetryData.lap_time.isnot(None),
            TelemetryData.lap_time > 50,
            TelemetryData.lap_time < 300
        )
        
        detailed_df = pd.read_sql(detailed_query.statement, session.bind)
        
        return df, detailed_df
    
    def fit_degradation_curve(self, lap_numbers, lap_times):
        """
        Fit degradation curve to lap times
        
        Uses exponential or polynomial fitting
        """
        if len(lap_numbers) < 3:
            return None, None
        
        # Remove outliers
        z_scores = np.abs((lap_times - np.mean(lap_times)) / np.std(lap_times))
        mask = z_scores < 2
        lap_numbers = lap_numbers[mask]
        lap_times = lap_times[mask]
        
        if len(lap_numbers) < 3:
            return None, None
        
        try:
            # Try linear + exponential degradation model
            # lap_time = base_time + degradation_rate * lap + exponential_term
            def degradation_model(x, base, linear_rate, exp_rate, exp_decay):
                return base + linear_rate * x + exp_rate * (1 - np.exp(-exp_decay * x))
            
            # Initial parameter estimates
            base_est = np.min(lap_times)
            linear_est = (lap_times[-1] - lap_times[0]) / len(lap_numbers)
            exp_rate_est = 0.1
            exp_decay_est = 0.1
            
            params, _ = curve_fit(
                degradation_model, lap_numbers, lap_times,
                p0=[base_est, linear_est, exp_rate_est, exp_decay_est],
                maxfev=1000
            )
            
            return degradation_model, params
            
        except:
            # Fallback to polynomial
            try:
                coeffs = np.polyfit(lap_numbers, lap_times, deg=min(3, len(lap_numbers) - 1))
                poly_func = np.poly1d(coeffs)
                return poly_func, coeffs
            except:
                # Simple linear
                coeffs = np.polyfit(lap_numbers, lap_times, deg=1)
                poly_func = np.poly1d(coeffs)
                return poly_func, coeffs
    
    def train(self, session):
        """Train degradation models for each compound"""
        df, detailed_df = self.prepare_data(session)
        
        compounds = df['compound'].unique()
        print(f"Training degradation models for compounds: {compounds}")
        
        for compound in compounds:
            if pd.isna(compound) or compound == 'nan':
                continue
            
            compound_data = detailed_df[detailed_df['compound'] == compound].copy()
            
            if len(compound_data) < 10:
                continue
            
            # Prepare features for ML model
            feature_cols = ['stint_length', 'track_temperature']
            categorical_cols = ['driver_name', 'track_name', 'track_type']
            
            # Encode categoricals
            for col in categorical_cols:
                if col in compound_data.columns:
                    le = LabelEncoder()
                    compound_data[col + '_encoded'] = le.fit_transform(
                        compound_data[col].astype(str).fillna('unknown')
                    )
                    self.label_encoders[f'{compound}_{col}'] = le
                    feature_cols.append(col + '_encoded')
            
            # Aggregate by stint to get degradation rates
            stint_groups = compound_data.groupby(['driver_name', 'stint_start_lap'])
            
            X_list = []
            y_list = []
            
            for (driver, start_lap), group in stint_groups:
                group = group.sort_values('lap_number')
                lap_nums = group['lap_number'].values - start_lap + 1  # Relative lap numbers
                lap_times = group['lap_time'].values
                
                if len(lap_nums) < 3:
                    continue
                
                # Fit degradation curve
                curve_func, params = self.fit_degradation_curve(lap_nums, lap_times)
                
                if curve_func is None:
                    continue
                
                # Calculate degradation metrics
                base_time = lap_times[0]
                end_time = lap_times[-1]
                degradation_rate = (end_time - base_time) / len(lap_nums)
                
                # Prepare features
                features = {
                    'stint_length': len(lap_nums),
                    'track_temperature': group['track_temperature'].mean() if 'track_temperature' in group.columns else 35
                }
                
                for col in categorical_cols:
                    if col in group.columns:
                        encoded_col = col + '_encoded'
                        if f'{compound}_{col}' in self.label_encoders:
                            try:
                                features[encoded_col] = self.label_encoders[f'{compound}_{col}'].transform(
                                    [str(group[col].iloc[0])]
                                )[0]
                            except:
                                features[encoded_col] = 0
                
                X_list.append([features.get(col, 0) for col in feature_cols])
                y_list.append(degradation_rate)
            
            if len(X_list) < 5:
                continue
            
            X = np.array(X_list)
            y = np.array(y_list)
            
            # Train model
            model = GradientBoostingRegressor(
                n_estimators=config.TYRE_DEGRADATION_MODEL_PARAMS['n_estimators'],
                max_depth=config.TYRE_DEGRADATION_MODEL_PARAMS['max_depth'],
                learning_rate=config.TYRE_DEGRADATION_MODEL_PARAMS['learning_rate'],
                random_state=config.RANDOM_STATE
            )
            
            model.fit(X, y)
            self.models[compound] = model
            
            # Evaluate
            y_pred = model.predict(X)
            rmse = np.sqrt(mean_squared_error(y, y_pred))
            mae = mean_absolute_error(y, y_pred)
            r2 = r2_score(y, y_pred)
            
            print(f"{compound}: RMSE={rmse:.4f}s/lap, MAE={mae:.4f}s/lap, R²={r2:.3f}")
        
        print(f"Trained models for {len(self.models)} compounds")
    
    def predict_degradation(self, compound, stint_length, driver_name=None, 
                          track_name=None, track_temperature=35):
        """
        Predict degradation rate for given conditions
        
        Returns degradation curve parameters
        """
        if compound not in self.models:
            # Default degradation rates (seconds per lap)
            default_rates = {
                'SOFT': 0.15,
                'MEDIUM': 0.10,
                'HARD': 0.08,
                'INTERMEDIATE': 0.20,
                'WET': 0.25
            }
            base_degradation = default_rates.get(compound, 0.12)
        else:
            # Prepare features
            feature_cols = ['stint_length', 'track_temperature']
            categorical_cols = ['driver_name', 'track_name', 'track_type']
            
            features = {
                'stint_length': stint_length,
                'track_temperature': track_temperature
            }
            
            for col in categorical_cols:
                encoded_col = col + '_encoded'
                if f'{compound}_{col}' in self.label_encoders:
                    try:
                        value = driver_name if col == 'driver_name' else (track_name if col == 'track_name' else 'permanent')
                        features[encoded_col] = self.label_encoders[f'{compound}_{col}'].transform([str(value)])[0]
                    except:
                        features[encoded_col] = 0
                else:
                    features[encoded_col] = 0
            
            # Get all feature columns used during training
            model = self.models[compound]
            # Predict degradation rate
            X = np.array([[features.get(col, 0) for col in feature_cols + [c + '_encoded' for c in categorical_cols]]])
            degradation_rate = model.predict(X)[0]
            base_degradation = max(0, degradation_rate)
        
        # Generate degradation curve
        laps = np.arange(1, stint_length + 1)
        # Simple linear degradation model
        base_time = 90.0  # Base lap time (will be adjusted)
        degradation_curve = base_time + base_degradation * (laps - 1)
        
        return {
            'degradation_rate': float(base_degradation),
            'laps': laps.tolist(),
            'predicted_times': degradation_curve.tolist(),
            'base_time': float(base_time)
        }
    
    def save(self, filepath):
        """Save model"""
        model_data = {
            'models': self.models,
            'label_encoders': self.label_encoders
        }
        joblib.dump(model_data, filepath)
        print(f"Tyre degradation model saved to {filepath}")
    
    def load(self, filepath):
        """Load model"""
        model_data = joblib.load(filepath)
        self.models = model_data['models']
        self.label_encoders = model_data['label_encoders']
        print(f"Tyre degradation model loaded from {filepath}")

def train_tyre_degradation_model():
    """Train tyre degradation model"""
    print("Training Tyre Degradation Model...")
    session = get_session()
    model = TyreDegradationModel()
    
    try:
        model.train(session)
        model_path = config.MODELS_DIR / 'tyre_degradation.pkl'
        model.save(str(model_path))
        return model
    finally:
        session.close()

if __name__ == "__main__":
    train_tyre_degradation_model()

