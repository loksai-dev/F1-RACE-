"""
Pit Strategy Optimizer
Optimizes pit stop strategy including first pit, compound order, and stint lengths
"""
import pandas as pd
import numpy as np
from itertools import product
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ml_models.race_time_predictor import RaceTimePredictor
from ml_models.tyre_degradation import TyreDegradationModel
from database.models import get_session, Race, Track, Driver
import config

class PitStrategyOptimizer:
    """Optimizes pit stop strategies"""
    
    def __init__(self, race_time_predictor=None, tyre_degradation_model=None):
        self.race_time_predictor = race_time_predictor
        self.tyre_degradation_model = tyre_degradation_model
        
    def calculate_stint_time(self, compound, start_lap, end_lap, base_lap_time,
                            driver_name, track_name, track_temperature, rainfall=0):
        """Calculate total time for a stint"""
        if self.race_time_predictor is None:
            # Simple estimation
            degradation = 0.1 * (end_lap - start_lap + 1)
            return base_lap_time * (end_lap - start_lap + 1) + degradation * (end_lap - start_lap + 1) ** 2 / 2
        
        total_time = 0
        for lap in range(start_lap, end_lap + 1):
            features = {
                'driver_name': driver_name,
                'track_name': track_name,
                'compound': compound,
                'lap_number': lap,
                'stint_length': end_lap - start_lap + 1,
                'air_temperature': track_temperature - 10,
                'track_temperature': track_temperature,
                'rainfall': rainfall
            }
            
            prediction = self.race_time_predictor.predict(features)
            total_time += prediction['predicted_lap_time']
        
        return total_time
    
    def optimize_strategy(self, total_laps, available_compounds, driver_name, track_name,
                         track_temperature=35, rainfall=0, pit_time=20, base_lap_time=90):
        """
        Optimize pit stop strategy
        
        Args:
            total_laps: Total number of laps in race
            available_compounds: List of available compounds (e.g., ['SOFT', 'MEDIUM', 'HARD'])
            driver_name: Driver name
            track_name: Track name
            track_temperature: Track temperature in Celsius
            rainfall: Rainfall in mm
            pit_time: Pit stop time in seconds
            base_lap_time: Base lap time in seconds
        
        Returns:
            Best strategy with pit laps, compounds, and estimated time
        """
        best_strategy = None
        best_time = float('inf')
        
        # Try different number of stops (1, 2, 3)
        for num_stops in [1, 2, 3]:
            if num_stops == 1:
                # One stop: start on one compound, pit once
                for start_compound in available_compounds:
                    for pit_lap in range(5, total_laps - 4):
                        end_compound = [c for c in available_compounds if c != start_compound][0] if len(available_compounds) > 1 else start_compound
                        
                        # First stint
                        stint1_time = self.calculate_stint_time(
                            start_compound, 1, pit_lap, base_lap_time,
                            driver_name, track_name, track_temperature, rainfall
                        )
                        
                        # Second stint
                        stint2_time = self.calculate_stint_time(
                            end_compound, pit_lap + 1, total_laps, base_lap_time,
                            driver_name, track_name, track_temperature, rainfall
                        )
                        
                        total_time = stint1_time + stint2_time + pit_time
                        
                        if total_time < best_time:
                            best_time = total_time
                            best_strategy = {
                                'num_stops': 1,
                                'pit_laps': [pit_lap],
                                'compounds': [start_compound, end_compound],
                                'estimated_time': total_time,
                                'stint_lengths': [pit_lap, total_laps - pit_lap]
                            }
            
            elif num_stops == 2:
                # Two stops: start, pit1, pit2
                for start_compound in available_compounds:
                    for pit1_lap in range(5, total_laps - 10):
                        for pit2_lap in range(pit1_lap + 5, total_laps - 4):
                            remaining_compounds = [c for c in available_compounds if c != start_compound]
                            
                            if len(remaining_compounds) >= 2:
                                mid_compound = remaining_compounds[0]
                                end_compound = remaining_compounds[1]
                            elif len(remaining_compounds) == 1:
                                mid_compound = remaining_compounds[0]
                                end_compound = start_compound
                            else:
                                mid_compound = start_compound
                                end_compound = start_compound
                            
                            # Stint 1
                            stint1_time = self.calculate_stint_time(
                                start_compound, 1, pit1_lap, base_lap_time,
                                driver_name, track_name, track_temperature, rainfall
                            )
                            
                            # Stint 2
                            stint2_time = self.calculate_stint_time(
                                mid_compound, pit1_lap + 1, pit2_lap, base_lap_time,
                                driver_name, track_name, track_temperature, rainfall
                            )
                            
                            # Stint 3
                            stint3_time = self.calculate_stint_time(
                                end_compound, pit2_lap + 1, total_laps, base_lap_time,
                                driver_name, track_name, track_temperature, rainfall
                            )
                            
                            total_time = stint1_time + stint2_time + stint3_time + 2 * pit_time
                            
                            if total_time < best_time:
                                best_time = total_time
                                best_strategy = {
                                    'num_stops': 2,
                                    'pit_laps': [pit1_lap, pit2_lap],
                                    'compounds': [start_compound, mid_compound, end_compound],
                                    'estimated_time': total_time,
                                    'stint_lengths': [pit1_lap, pit2_lap - pit1_lap, total_laps - pit2_lap]
                                }
            
            elif num_stops == 3:
                # Three stops (less common, but included)
                for start_compound in available_compounds:
                    for pit1_lap in range(5, total_laps - 15):
                        for pit2_lap in range(pit1_lap + 5, total_laps - 10):
                            for pit3_lap in range(pit2_lap + 5, total_laps - 4):
                                # Simple compound rotation
                                compounds_cycle = available_compounds * 2
                                mid1_compound = compounds_cycle[1] if len(compounds_cycle) > 1 else start_compound
                                mid2_compound = compounds_cycle[2] if len(compounds_cycle) > 2 else start_compound
                                end_compound = compounds_cycle[3] if len(compounds_cycle) > 3 else start_compound
                                
                                stint1_time = self.calculate_stint_time(
                                    start_compound, 1, pit1_lap, base_lap_time,
                                    driver_name, track_name, track_temperature, rainfall
                                )
                                stint2_time = self.calculate_stint_time(
                                    mid1_compound, pit1_lap + 1, pit2_lap, base_lap_time,
                                    driver_name, track_name, track_temperature, rainfall
                                )
                                stint3_time = self.calculate_stint_time(
                                    mid2_compound, pit2_lap + 1, pit3_lap, base_lap_time,
                                    driver_name, track_name, track_temperature, rainfall
                                )
                                stint4_time = self.calculate_stint_time(
                                    end_compound, pit3_lap + 1, total_laps, base_lap_time,
                                    driver_name, track_name, track_temperature, rainfall
                                )
                                
                                total_time = stint1_time + stint2_time + stint3_time + stint4_time + 3 * pit_time
                                
                                if total_time < best_time:
                                    best_time = total_time
                                    best_strategy = {
                                        'num_stops': 3,
                                        'pit_laps': [pit1_lap, pit2_lap, pit3_lap],
                                        'compounds': [start_compound, mid1_compound, mid2_compound, end_compound],
                                        'estimated_time': total_time,
                                        'stint_lengths': [
                                            pit1_lap,
                                            pit2_lap - pit1_lap,
                                            pit3_lap - pit2_lap,
                                            total_laps - pit3_lap
                                        ]
                                    }
        
        if best_strategy:
            # Calculate undercut/overcut advantage
            best_strategy['undercut_advantage'] = self.calculate_undercut_advantage(
                best_strategy, total_laps, driver_name, track_name, track_temperature, rainfall, pit_time, base_lap_time
            )
            best_strategy['confidence'] = 0.75  # Placeholder
        
        return best_strategy
    
    def calculate_undercut_advantage(self, strategy, total_laps, driver_name, track_name,
                                    track_temperature, rainfall, pit_time, base_lap_time):
        """Calculate undercut/overcut advantage for pit windows"""
        advantages = {}
        
        for i, pit_lap in enumerate(strategy['pit_laps']):
            # Undercut: pit 1 lap earlier
            if pit_lap > 1:
                undercut_pit_lap = pit_lap - 1
                # Simplified calculation
                advantages[f'undercut_lap_{pit_lap}'] = 0.5  # seconds advantage (placeholder)
            
            # Overcut: pit 1 lap later
            if pit_lap < total_laps - 1:
                overcut_pit_lap = pit_lap + 1
                advantages[f'overcut_lap_{pit_lap}'] = -0.3  # seconds disadvantage (placeholder)
        
        return advantages
    
    def simulate_strategy(self, strategy, total_laps, driver_name, track_name,
                         track_temperature=35, rainfall=0, base_lap_time=90):
        """Simulate a strategy and return lap-by-lap predictions"""
        simulation = {
            'laps': [],
            'lap_times': [],
            'compounds': [],
            'cumulative_time': []
        }
        
        current_lap = 1
        compound_idx = 0
        
        for stint_length in strategy['stint_lengths']:
            compound = strategy['compounds'][compound_idx]
            
            for lap in range(current_lap, current_lap + stint_length):
                if lap > total_laps:
                    break
                
                features = {
                    'driver_name': driver_name,
                    'track_name': track_name,
                    'compound': compound,
                    'lap_number': lap - current_lap + 1,  # Relative to stint
                    'stint_length': stint_length,
                    'air_temperature': track_temperature - 10,
                    'track_temperature': track_temperature,
                    'rainfall': rainfall
                }
                
                if self.race_time_predictor:
                    prediction = self.race_time_predictor.predict(features)
                    lap_time = prediction['predicted_lap_time']
                else:
                    # Simple estimation
                    degradation = 0.1 * (lap - current_lap + 1)
                    lap_time = base_lap_time + degradation
                
                simulation['laps'].append(lap)
                simulation['lap_times'].append(lap_time)
                simulation['compounds'].append(compound)
                simulation['cumulative_time'].append(
                    sum(simulation['lap_times']) if simulation['lap_times'] else lap_time
                )
            
            current_lap += stint_length
            compound_idx += 1
        
        return simulation

def optimize_pit_strategy(driver_name, track_name, total_laps=58, 
                         available_compounds=['SOFT', 'MEDIUM', 'HARD'],
                         track_temperature=35, rainfall=0):
    """Convenience function to optimize strategy"""
    session = get_session()
    
    try:
        # Load models if available
        race_time_predictor = None
        tyre_degradation_model = None
        
        race_time_model_path = config.MODELS_DIR / 'race_time_predictor.pkl'
        if race_time_model_path.exists():
            race_time_predictor = RaceTimePredictor()
            race_time_predictor.load(str(race_time_model_path))
        
        optimizer = PitStrategyOptimizer(race_time_predictor, tyre_degradation_model)
        
        strategy = optimizer.optimize_strategy(
            total_laps=total_laps,
            available_compounds=available_compounds,
            driver_name=driver_name,
            track_name=track_name,
            track_temperature=track_temperature,
            rainfall=rainfall
        )
        
        return strategy
        
    finally:
        session.close()

if __name__ == "__main__":
    # Example usage
    strategy = optimize_pit_strategy(
        driver_name="VER",
        track_name="Monaco",
        total_laps=78,
        available_compounds=['SOFT', 'MEDIUM', 'HARD']
    )
    print(f"Optimal strategy: {strategy}")

