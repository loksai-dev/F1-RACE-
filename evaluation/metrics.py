"""
Evaluation Metrics and Benchmarking
Provides RMSE, MAPE, MAE, cross-validation, and leaderboards
"""
import pandas as pd
import numpy as np
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
from sklearn.model_selection import cross_val_score, KFold
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.models import get_session, Prediction, RaceResult, TelemetryData
from ml_models.race_time_predictor import RaceTimePredictor
import config

class ModelEvaluator:
    """Evaluates ML models with comprehensive metrics"""
    
    def __init__(self):
        self.metrics_history = []
    
    def calculate_rmse(self, y_true, y_pred):
        """Calculate Root Mean Squared Error"""
        return np.sqrt(mean_squared_error(y_true, y_pred))
    
    def calculate_mae(self, y_true, y_pred):
        """Calculate Mean Absolute Error"""
        return mean_absolute_error(y_true, y_pred)
    
    def calculate_mape(self, y_true, y_pred):
        """Calculate Mean Absolute Percentage Error"""
        y_true = np.array(y_true)
        y_pred = np.array(y_pred)
        # Avoid division by zero
        mask = y_true != 0
        if np.sum(mask) == 0:
            return np.inf
        return np.mean(np.abs((y_true[mask] - y_pred[mask]) / y_true[mask])) * 100
    
    def calculate_r2(self, y_true, y_pred):
        """Calculate R² Score"""
        return r2_score(y_true, y_pred)
    
    def evaluate_model(self, y_true, y_pred, model_name="Model"):
        """Comprehensive model evaluation"""
        metrics = {
            'model_name': model_name,
            'rmse': self.calculate_rmse(y_true, y_pred),
            'mae': self.calculate_mae(y_true, y_pred),
            'mape': self.calculate_mape(y_true, y_pred),
            'r2_score': self.calculate_r2(y_true, y_pred),
            'timestamp': datetime.utcnow()
        }
        
        self.metrics_history.append(metrics)
        
        print(f"\n{model_name} Evaluation Metrics:")
        print(f"RMSE: {metrics['rmse']:.4f}")
        print(f"MAE: {metrics['mae']:.4f}")
        print(f"MAPE: {metrics['mape']:.2f}%")
        print(f"R² Score: {metrics['r2_score']:.4f}")
        
        return metrics
    
    def cross_validate_model(self, model, X, y, cv_folds=5, scoring='neg_mean_squared_error'):
        """Perform cross-validation"""
        kf = KFold(n_splits=cv_folds, shuffle=True, random_state=config.RANDOM_STATE)
        
        scores = cross_val_score(model, X, y, cv=kf, scoring=scoring, n_jobs=-1)
        
        if scoring == 'neg_mean_squared_error':
            rmse_scores = np.sqrt(-scores)
            return {
                'mean_rmse': rmse_scores.mean(),
                'std_rmse': rmse_scores.std(),
                'scores': rmse_scores.tolist()
            }
        else:
            return {
                'mean_score': scores.mean(),
                'std_score': scores.std(),
                'scores': scores.tolist()
            }
    
    def plot_predictions_vs_actual(self, y_true, y_pred, model_name="Model", save_path=None):
        """Plot predictions vs actual values"""
        plt.figure(figsize=(10, 6))
        plt.scatter(y_true, y_pred, alpha=0.5)
        plt.plot([y_true.min(), y_true.max()], [y_true.min(), y_true.max()], 'r--', lw=2)
        plt.xlabel('Actual Values')
        plt.ylabel('Predicted Values')
        plt.title(f'{model_name} - Predictions vs Actual')
        plt.grid(True, alpha=0.3)
        
        # Add metrics to plot
        rmse = self.calculate_rmse(y_true, y_pred)
        r2 = self.calculate_r2(y_true, y_pred)
        plt.text(0.05, 0.95, f'RMSE: {rmse:.3f}\nR²: {r2:.3f}', 
                transform=plt.gca().transAxes, verticalalignment='top',
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()
    
    def plot_residuals(self, y_true, y_pred, model_name="Model", save_path=None):
        """Plot residuals"""
        residuals = y_true - y_pred
        
        fig, axes = plt.subplots(1, 2, figsize=(14, 5))
        
        # Residuals vs predicted
        axes[0].scatter(y_pred, residuals, alpha=0.5)
        axes[0].axhline(y=0, color='r', linestyle='--')
        axes[0].set_xlabel('Predicted Values')
        axes[0].set_ylabel('Residuals')
        axes[0].set_title(f'{model_name} - Residuals vs Predicted')
        axes[0].grid(True, alpha=0.3)
        
        # Residuals distribution
        axes[1].hist(residuals, bins=30, edgecolor='black', alpha=0.7)
        axes[1].axvline(x=0, color='r', linestyle='--')
        axes[1].set_xlabel('Residuals')
        axes[1].set_ylabel('Frequency')
        axes[1].set_title(f'{model_name} - Residuals Distribution')
        axes[1].grid(True, alpha=0.3)
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()
    
    def generate_leaderboard(self, top_n=10):
        """Generate model leaderboard"""
        if not self.metrics_history:
            return pd.DataFrame()
        
        df = pd.DataFrame(self.metrics_history)
        df = df.sort_values('rmse').head(top_n)
        
        print("\nModel Leaderboard (Top 10 by RMSE):")
        print(df[['model_name', 'rmse', 'mae', 'mape', 'r2_score']].to_string(index=False))
        
        return df
    
    def compare_models(self, results_dict):
        """Compare multiple models"""
        comparison = []
        
        for model_name, (y_true, y_pred) in results_dict.items():
            metrics = self.evaluate_model(y_true, y_pred, model_name)
            comparison.append(metrics)
        
        comparison_df = pd.DataFrame(comparison)
        comparison_df = comparison_df.sort_values('rmse')
        
        print("\nModel Comparison:")
        print(comparison_df[['model_name', 'rmse', 'mae', 'mape', 'r2_score']].to_string(index=False))
        
        return comparison_df

def evaluate_race_time_model():
    """Evaluate race time prediction model"""
    print("Evaluating Race Time Prediction Model...")
    
    session = get_session()
    evaluator = ModelEvaluator()
    predictor = RaceTimePredictor()
    
    try:
        X, y, df = predictor.prepare_features(session)
        
        # Split data
        from sklearn.model_selection import train_test_split
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=config.TEST_SIZE, random_state=config.RANDOM_STATE
        )
        
        # Train model
        predictor.train(X, y)
        
        # Evaluate on test set
        if predictor.model_type in ['xgboost', 'lightgbm']:
            y_pred = predictor.model.predict(X_test)
        else:
            X_test_scaled = predictor.scaler.transform(X_test)
            y_pred = predictor.model.predict(X_test_scaled)
        
        metrics = evaluator.evaluate_model(y_test, y_pred, "Race Time Predictor")
        
        # Generate plots
        plots_dir = config.BASE_DIR / "evaluation" / "plots"
        plots_dir.mkdir(exist_ok=True, parents=True)
        
        evaluator.plot_predictions_vs_actual(
            y_test, y_pred, "Race Time Predictor",
            save_path=str(plots_dir / "race_time_predictions.png")
        )
        
        evaluator.plot_residuals(
            y_test, y_pred, "Race Time Predictor",
            save_path=str(plots_dir / "race_time_residuals.png")
        )
        
        # Cross-validation
        cv_results = evaluator.cross_validate_model(
            predictor.model, X, y, cv_folds=config.CROSS_VALIDATION_FOLDS
        )
        print(f"\nCross-Validation RMSE: {cv_results['mean_rmse']:.4f} ± {cv_results['std_rmse']:.4f}")
        
        return metrics, cv_results
        
    finally:
        session.close()

if __name__ == "__main__":
    evaluate_race_time_model()

