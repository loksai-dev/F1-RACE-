"""
Flask API for F1 Race Performance & Strategy AI Analyzer
Provides REST API endpoints for predictions
"""
from flask import Flask, request, jsonify
from flask_cors import CORS
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.models import get_session, Driver, Track
from ml_models.race_time_predictor import RaceTimePredictor
from ml_models.pit_strategy_optimizer import PitStrategyOptimizer
from ml_models.risk_detector import RiskDetector
from llm_integration.openai_chatbot import F1StrategyChatbot
import config

app = Flask(__name__)
CORS(app)

# Load models
race_time_predictor = None
strategy_optimizer = None
risk_detector = None
chatbot = None

def load_models():
    """Load ML models"""
    global race_time_predictor, strategy_optimizer, risk_detector, chatbot
    
    try:
        race_time_model_path = config.MODELS_DIR / 'race_time_predictor.pkl'
        if race_time_model_path.exists():
            race_time_predictor = RaceTimePredictor()
            race_time_predictor.load(str(race_time_model_path))
            strategy_optimizer = PitStrategyOptimizer(race_time_predictor)
    except Exception as e:
        print(f"Warning: Could not load race time model: {e}")
    
    try:
        risk_model_path = config.MODELS_DIR / 'risk_detector.pkl'
        if risk_model_path.exists():
            risk_detector = RiskDetector()
            risk_detector.load(str(risk_model_path))
    except Exception as e:
        print(f"Warning: Could not load risk detector: {e}")
    
    try:
        chatbot = F1StrategyChatbot()
    except Exception as e:
        print(f"Warning: Could not initialize chatbot: {e}")

# Load models on startup
load_models()

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'models_loaded': {
        'race_time': race_time_predictor is not None,
        'risk_detector': risk_detector is not None
    }})

@app.route('/api/predict/lap-time', methods=['POST'])
def predict_lap_time():
    """Predict lap time"""
    data = request.json
    
    required_fields = ['driver_name', 'track_name', 'compound', 'lap_number']
    if not all(field in data for field in required_fields):
        return jsonify({'error': f'Missing required fields: {required_fields}'}), 400
    
    # If model not loaded, return estimated prediction
    if race_time_predictor is None:
        base_time = 90.0
        compound_multiplier = {
            'SOFT': 1.0,
            'MEDIUM': 1.02,
            'HARD': 1.05,
            'INTERMEDIATE': 1.10,
            'WET': 1.15
        }
        degradation = 0.1 * data.get('lap_number', 10)
        rain_penalty = 2.0 * data.get('rainfall', 0)
        
        predicted_time = base_time * compound_multiplier.get(data['compound'], 1.0) + degradation + rain_penalty
        
        return jsonify({
            'predicted_lap_time': round(predicted_time, 2),
            'confidence': 0.70,
            'confidence_interval_lower': round(predicted_time * 0.95, 2),
            'confidence_interval_upper': round(predicted_time * 1.05, 2),
            'note': 'Using estimated prediction (model not trained)'
        })
    
    try:
        prediction = race_time_predictor.predict({
            'driver_name': data['driver_name'],
            'track_name': data['track_name'],
            'compound': data['compound'],
            'lap_number': data.get('lap_number', 10),
            'stint_length': data.get('stint_length', 20),
            'air_temperature': data.get('air_temperature', 25),
            'track_temperature': data.get('track_temperature', 35),
            'rainfall': data.get('rainfall', 0)
        })
        
        return jsonify(prediction)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/optimize/strategy', methods=['POST'])
def optimize_strategy():
    """Optimize pit stop strategy"""
    data = request.json
    
    required_fields = ['driver_name', 'track_name', 'total_laps']
    if not all(field in data for field in required_fields):
        return jsonify({'error': f'Missing required fields: {required_fields}'}), 400
    
    # If model not loaded, return estimated strategy
    if strategy_optimizer is None:
        total_laps = data['total_laps']
        compounds = data.get('available_compounds', ['SOFT', 'MEDIUM', 'HARD'])
        
        # Simple 2-stop strategy
        pit1 = total_laps // 3
        pit2 = (total_laps * 2) // 3
        
        return jsonify({
            'num_stops': 2,
            'pit_laps': [pit1, pit2],
            'compounds': [compounds[0], compounds[1] if len(compounds) > 1 else compounds[0], compounds[-1]],
            'estimated_total_time': total_laps * 90.0 + 40,  # Base time + 2 pit stops
            'stint_lengths': [pit1, pit2 - pit1, total_laps - pit2],
            'confidence': 0.65,
            'note': 'Using estimated strategy (model not trained)'
        })
    
    try:
        strategy = strategy_optimizer.optimize_strategy(
            total_laps=data['total_laps'],
            available_compounds=data.get('available_compounds', ['SOFT', 'MEDIUM', 'HARD']),
            driver_name=data['driver_name'],
            track_name=data['track_name'],
            track_temperature=data.get('track_temperature', 35),
            rainfall=data.get('rainfall', 0)
        )
        
        if strategy:
            return jsonify(strategy)
        else:
            return jsonify({'error': 'Could not find optimal strategy'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/predict/risks', methods=['POST'])
def predict_risks():
    """Predict race risks"""
    data = request.json
    
    required_fields = ['track_name']
    if not all(field in data for field in required_fields):
        return jsonify({'error': f'Missing required fields: {required_fields}'}), 400
    
    # If model not loaded, return estimated risks
    if risk_detector is None:
        rainfall = data.get('rainfall', 0)
        humidity = data.get('humidity', 50)
        
        return jsonify({
            'safety_car': min(0.15 + (rainfall * 0.05), 0.4),
            'dnf': min(0.05 + (rainfall * 0.03), 0.15),
            'rain_risk': min(0.1 + (humidity / 100) * 0.3, 0.6),
            'mechanical_failure': 0.05,
            'note': 'Using estimated risks (model not trained)'
        })
    
    try:
        risks = risk_detector.predict_risks(
            track_name=data['track_name'],
            year=data.get('year', 2023),
            rainfall=data.get('rainfall', 0),
            humidity=data.get('humidity', 50),
            air_temperature=data.get('air_temperature', 25),
            track_temperature=data.get('track_temperature', 35),
            pressure=data.get('pressure', 1013)
        )
        
        return jsonify(risks)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/drivers', methods=['GET'])
def get_drivers():
    """Get list of drivers"""
    session = get_session()
    try:
        drivers = session.query(Driver).all()
        if not drivers:
            # Return fallback data if database is empty
            return jsonify([
                {'id': 1, 'name': 'VER', 'abbreviation': 'VER', 'team': 'Red Bull Racing', 'driver_number': 33},
                {'id': 2, 'name': 'HAM', 'abbreviation': 'HAM', 'team': 'Mercedes', 'driver_number': 44},
                {'id': 3, 'name': 'LEC', 'abbreviation': 'LEC', 'team': 'Ferrari', 'driver_number': 16},
                {'id': 4, 'name': 'NOR', 'abbreviation': 'NOR', 'team': 'McLaren', 'driver_number': 4},
                {'id': 5, 'name': 'PER', 'abbreviation': 'PER', 'team': 'Red Bull Racing', 'driver_number': 11},
                {'id': 6, 'name': 'SAI', 'abbreviation': 'SAI', 'team': 'Ferrari', 'driver_number': 55},
                {'id': 7, 'name': 'RUS', 'abbreviation': 'RUS', 'team': 'Mercedes', 'driver_number': 63},
                {'id': 8, 'name': 'ALO', 'abbreviation': 'ALO', 'team': 'Aston Martin', 'driver_number': 14},
            ])
        return jsonify([{
            'id': d.id,
            'name': d.name,
            'abbreviation': d.abbreviation,
            'team': d.team,
            'driver_number': d.driver_number
        } for d in drivers])
    except Exception as e:
        # Return fallback data on error
        return jsonify([
            {'id': 1, 'name': 'VER', 'abbreviation': 'VER', 'team': 'Red Bull Racing', 'driver_number': 33},
            {'id': 2, 'name': 'HAM', 'abbreviation': 'HAM', 'team': 'Mercedes', 'driver_number': 44},
            {'id': 3, 'name': 'LEC', 'abbreviation': 'LEC', 'team': 'Ferrari', 'driver_number': 16},
        ])
    finally:
        session.close()

@app.route('/api/tracks', methods=['GET'])
def get_tracks():
    """Get list of tracks"""
    session = get_session()
    try:
        tracks = session.query(Track).all()
        if not tracks:
            # Return fallback data if database is empty
            return jsonify([
                {'id': 1, 'name': 'Monaco', 'country': 'Monaco', 'location': 'Monte Carlo', 'track_type': 'street'},
                {'id': 2, 'name': 'Silverstone', 'country': 'United Kingdom', 'location': 'Silverstone', 'track_type': 'permanent'},
                {'id': 3, 'name': 'Suzuka', 'country': 'Japan', 'location': 'Suzuka', 'track_type': 'permanent'},
                {'id': 4, 'name': 'Monza', 'country': 'Italy', 'location': 'Monza', 'track_type': 'permanent'},
                {'id': 5, 'name': 'Spa-Francorchamps', 'country': 'Belgium', 'location': 'Spa', 'track_type': 'permanent'},
                {'id': 6, 'name': 'Interlagos', 'country': 'Brazil', 'location': 'São Paulo', 'track_type': 'permanent'},
                {'id': 7, 'name': 'Abu Dhabi', 'country': 'UAE', 'location': 'Yas Island', 'track_type': 'permanent'},
                {'id': 8, 'name': 'Singapore', 'country': 'Singapore', 'location': 'Marina Bay', 'track_type': 'street'},
            ])
        return jsonify([{
            'id': t.id,
            'name': t.name,
            'country': t.country,
            'location': t.location,
            'track_type': t.track_type
        } for t in tracks])
    except Exception as e:
        # Return fallback data on error
        return jsonify([
            {'id': 1, 'name': 'Monaco', 'country': 'Monaco', 'location': 'Monte Carlo', 'track_type': 'street'},
            {'id': 2, 'name': 'Silverstone', 'country': 'United Kingdom', 'location': 'Silverstone', 'track_type': 'permanent'},
            {'id': 3, 'name': 'Suzuka', 'country': 'Japan', 'location': 'Suzuka', 'track_type': 'permanent'},
        ])
    finally:
        session.close()

@app.route('/api/chatbot', methods=['POST'])
def chatbot_endpoint():
    """Chatbot endpoint"""
    data = request.json
    
    if 'message' not in data:
        return jsonify({'error': 'Missing message field'}), 400
    
    # If chatbot not available, return simple response
    if chatbot is None:
        message = data['message'].lower()
        if 'tyre' in message or 'compound' in message:
            return jsonify({'response': 'For optimal tyre selection, consider track temperature, weather conditions, and race strategy. SOFT tyres offer maximum pace but degrade faster, while HARD tyres last longer but are slower.'})
        elif 'strategy' in message or 'pit' in message:
            return jsonify({'response': 'A typical F1 strategy involves 1-2 pit stops. Consider track characteristics, tyre degradation, and weather when planning your strategy.'})
        elif 'verstappen' in message or 'ver' in message:
            return jsonify({'response': 'Max Verstappen (Red Bull Racing, #33) is known for aggressive driving and strong race pace. He typically performs well on high-speed tracks.'})
        else:
            return jsonify({'response': 'I can help you with F1 strategy questions about tyres, pit stops, drivers, and race predictions. Ask me anything!'})
    
    try:
        response = chatbot.chat(data['message'])
        return jsonify({'response': response})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)

