"""
OpenAI LLM Integration for Natural Language Queries
Converts natural language to SQL queries and ML predictions
"""
import openai
import json
import re
from typing import Dict, List, Any
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.models import get_session, Driver, Track, Race, RaceResult, TelemetryData
from ml_models.race_time_predictor import RaceTimePredictor
from ml_models.pit_strategy_optimizer import PitStrategyOptimizer
from ml_models.risk_detector import RiskDetector
import config

class F1StrategyChatbot:
    """Chatbot for F1 strategy queries using OpenAI"""
    
    def __init__(self):
        openai.api_key = config.OPENAI_API_KEY
        self.client = openai.OpenAI(api_key=config.OPENAI_API_KEY)
        self.session = get_session()
        
        # Load ML models
        self.race_time_predictor = None
        self.strategy_optimizer = None
        self.risk_detector = None
        
        self._load_models()
    
    def _load_models(self):
        """Load trained ML models"""
        try:
            race_time_model_path = config.MODELS_DIR / 'race_time_predictor.pkl'
            if race_time_model_path.exists():
                self.race_time_predictor = RaceTimePredictor()
                self.race_time_predictor.load(str(race_time_model_path))
            
            risk_model_path = config.MODELS_DIR / 'risk_detector.pkl'
            if risk_model_path.exists():
                self.risk_detector = RiskDetector()
                self.risk_detector.load(str(risk_model_path))
            
            if self.race_time_predictor:
                self.strategy_optimizer = PitStrategyOptimizer(self.race_time_predictor)
        except Exception as e:
            print(f"Warning: Could not load some models: {e}")
    
    def extract_entities(self, query: str) -> Dict[str, Any]:
        """Extract entities from natural language query"""
        entities = {
            'driver': None,
            'track': None,
            'compound': None,
            'weather': None,
            'rain_probability': None,
            'stint_length': None,
            'lap_number': None,
            'strategy_type': None
        }
        
        # Extract driver name
        drivers = self.session.query(Driver.name, Driver.abbreviation).all()
        for driver in drivers:
            if driver.name.upper() in query.upper() or driver.abbreviation.upper() in query.upper():
                entities['driver'] = driver.name
                break
        
        # Extract track name
        tracks = self.session.query(Track.name).all()
        for track in tracks:
            if track.name.upper() in query.upper():
                entities['track'] = track.name
                break
        
        # Extract compound
        compounds = ['SOFT', 'MEDIUM', 'HARD', 'INTERMEDIATE', 'WET']
        for compound in compounds:
            if compound in query.upper():
                entities['compound'] = compound
                break
        
        # Extract rain probability
        rain_match = re.search(r'(\d+)%?\s*(?:rain|probability)', query, re.IGNORECASE)
        if rain_match:
            entities['rain_probability'] = int(rain_match.group(1))
        
        # Extract stint length or lap number
        lap_match = re.search(r'(\d+)\s*(?:lap|laps)', query, re.IGNORECASE)
        if lap_match:
            entities['stint_length'] = int(lap_match.group(1))
            entities['lap_number'] = int(lap_match.group(1))
        
        # Extract strategy type
        if 'one stop' in query.lower() or '1-stop' in query.lower():
            entities['strategy_type'] = 'one_stop'
        elif 'two stop' in query.lower() or '2-stop' in query.lower():
            entities['strategy_type'] = 'two_stop'
        elif 'three stop' in query.lower() or '3-stop' in query.lower():
            entities['strategy_type'] = 'three_stop'
        
        return entities
    
    def query_database(self, sql_query: str) -> List[Dict]:
        """Execute SQL query and return results"""
        try:
            result = self.session.execute(sql_query)
            columns = result.keys()
            rows = result.fetchall()
            return [dict(zip(columns, row)) for row in rows]
        except Exception as e:
            return [{'error': str(e)}]
    
    def generate_sql_from_query(self, query: str) -> str:
        """Use OpenAI to generate SQL from natural language"""
        schema_info = """
        Database Schema:
        - drivers: id, driver_number, name, abbreviation, team
        - tracks: id, name, country, location, track_type
        - races: id, year, round_number, track_id, race_name, race_date
        - race_results: id, race_id, driver_id, position, points, fastest_lap_time
        - telemetry_data: id, race_id, driver_id, lap_number, lap_time, speed
        - tyre_stints: id, race_id, driver_id, compound, stint_start_lap, stint_end_lap
        - weather_snapshots: id, race_id, track_id, air_temperature, track_temperature, rainfall
        """
        
        prompt = f"""
        {schema_info}
        
        Convert the following natural language query to SQL:
        "{query}"
        
        Return ONLY the SQL query, no explanations. Use SQLite syntax.
        """
        
        try:
            response = self.client.chat.completions.create(
                model=config.OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": "You are a SQL query generator. Return only SQL queries."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=200
            )
            
            sql = response.choices[0].message.content.strip()
            # Remove markdown code blocks if present
            sql = re.sub(r'```sql\n?', '', sql)
            sql = re.sub(r'```\n?', '', sql)
            return sql.strip()
        except Exception as e:
            return f"SELECT 'Error generating SQL: {str(e)}' as error"
    
    def answer_strategy_question(self, query: str) -> str:
        """Answer strategy-related questions"""
        entities = self.extract_entities(query)
        
        # Handle specific question types
        if 'best tyre' in query.lower() or 'optimal compound' in query.lower():
            return self._answer_best_tyre_question(entities, query)
        elif 'strategy' in query.lower() and ('simulate' in query.lower() or 'recommend' in query.lower()):
            return self._answer_strategy_simulation(entities, query)
        elif 'predict' in query.lower() or 'lap time' in query.lower():
            return self._answer_lap_time_prediction(entities, query)
        elif 'risk' in query.lower() or 'safety car' in query.lower() or 'dnf' in query.lower():
            return self._answer_risk_question(entities, query)
        else:
            # Use OpenAI for general questions
            return self._answer_general_question(query, entities)
    
    def _answer_best_tyre_question(self, entities: Dict, query: str) -> str:
        """Answer questions about best tyre compound"""
        driver = entities.get('driver', 'VER')
        track = entities.get('track', 'Monaco')
        rain_prob = entities.get('rain_probability', 0)
        
        if rain_prob > 30:
            answer = f"For {driver} at {track} with {rain_prob}% rain probability, I recommend INTERMEDIATE or WET tyres. "
        else:
            # Use strategy optimizer to determine best compound
            if self.strategy_optimizer:
                try:
                    strategy = self.strategy_optimizer.optimize_strategy(
                        total_laps=58,
                        available_compounds=['SOFT', 'MEDIUM', 'HARD'],
                        driver_name=driver,
                        track_name=track,
                        rainfall=1 if rain_prob > 0 else 0
                    )
                    if strategy:
                        best_compound = strategy['compounds'][0]
                        answer = f"For {driver} at {track}, the optimal starting compound is {best_compound}. "
                        answer += f"Recommended strategy: {strategy['num_stops']}-stop with pits on laps {strategy['pit_laps']}. "
                        answer += f"Estimated total time: {strategy['estimated_time']:.1f} seconds."
                    else:
                        answer = f"For {driver} at {track}, I recommend starting on SOFT tyres for maximum pace, "
                        answer += "or MEDIUM tyres for better durability in a one-stop strategy."
                except:
                    answer = f"For {driver} at {track}, I recommend SOFT tyres for qualifying pace or MEDIUM for race durability."
            else:
                answer = f"For {driver} at {track}, I recommend SOFT tyres for maximum pace or MEDIUM for better durability."
        
        return answer
    
    def _answer_strategy_simulation(self, entities: Dict, query: str) -> str:
        """Answer strategy simulation questions"""
        driver = entities.get('driver', 'VER')
        track = entities.get('track', 'Monaco')
        strategy_type = entities.get('strategy_type', 'two_stop')
        
        if self.strategy_optimizer:
            try:
                num_stops = 1 if strategy_type == 'one_stop' else (2 if strategy_type == 'two_stop' else 3)
                
                strategy = self.strategy_optimizer.optimize_strategy(
                    total_laps=58,
                    available_compounds=['SOFT', 'MEDIUM', 'HARD'],
                    driver_name=driver,
                    track_name=track
                )
                
                if strategy:
                    simulation = self.strategy_optimizer.simulate_strategy(
                        strategy, 58, driver, track
                    )
                    
                    answer = f"Simulating {strategy_type.replace('_', '-')} strategy for {driver} at {track}:\n\n"
                    answer += f"Pit Stops: Laps {strategy['pit_laps']}\n"
                    answer += f"Compounds: {' → '.join(strategy['compounds'])}\n"
                    answer += f"Stint Lengths: {strategy['stint_lengths']}\n"
                    answer += f"Estimated Total Time: {strategy['estimated_time']:.1f} seconds\n"
                    answer += f"Confidence: {strategy.get('confidence', 0.75):.0%}"
                else:
                    answer = f"Could not generate strategy simulation for {driver} at {track}."
            except Exception as e:
                answer = f"Error simulating strategy: {str(e)}"
        else:
            answer = f"For {driver} at {track}, a {strategy_type.replace('_', '-')} strategy would typically involve "
            answer += "starting on SOFT tyres, pitting around lap 20-25, and finishing on MEDIUM or HARD tyres."
        
        return answer
    
    def _answer_lap_time_prediction(self, entities: Dict, query: str) -> str:
        """Answer lap time prediction questions"""
        driver = entities.get('driver', 'VER')
        track = entities.get('track', 'Monaco')
        compound = entities.get('compound', 'SOFT')
        lap_number = entities.get('lap_number', 10)
        
        if self.race_time_predictor:
            try:
                prediction = self.race_time_predictor.predict({
                    'driver_name': driver,
                    'track_name': track,
                    'compound': compound,
                    'lap_number': lap_number,
                    'stint_length': 20,
                    'air_temperature': 25,
                    'track_temperature': 35,
                    'rainfall': 0
                })
                
                answer = f"Predicted lap time for {driver} at {track} on {compound} tyres (lap {lap_number}): "
                answer += f"{prediction['predicted_lap_time']:.2f} seconds. "
                answer += f"Confidence interval: {prediction['confidence_interval_lower']:.2f}s - "
                answer += f"{prediction['confidence_interval_upper']:.2f}s"
            except Exception as e:
                answer = f"Error predicting lap time: {str(e)}"
        else:
            answer = f"Estimated lap time for {driver} at {track} on {compound} tyres: ~90-95 seconds (model not trained)."
        
        return answer
    
    def _answer_risk_question(self, entities: Dict, query: str) -> str:
        """Answer risk-related questions"""
        track = entities.get('track', 'Monaco')
        rain_prob = entities.get('rain_probability', 0)
        
        if self.risk_detector:
            try:
                risks = self.risk_detector.predict_risks(
                    track_name=track,
                    rainfall=1 if rain_prob > 0 else 0,
                    humidity=70 if rain_prob > 0 else 50
                )
                
                answer = f"Risk assessment for {track}:\n\n"
                answer += f"Safety Car Probability: {risks['safety_car']:.1%}\n"
                answer += f"DNF Risk: {risks['dnf']:.1%}\n"
                answer += f"Rain Risk: {risks['rain_risk']:.1%}\n"
                answer += f"Mechanical Failure Risk: {risks['mechanical_failure']:.1%}"
            except Exception as e:
                answer = f"Error assessing risks: {str(e)}"
        else:
            answer = f"For {track}, typical risks: Safety Car ~15%, DNF ~5-8%, Rain depends on weather forecast."
        
        return answer
    
    def _answer_general_question(self, query: str, entities: Dict) -> str:
        """Use OpenAI to answer general questions"""
        context = f"""
        You are an F1 strategy expert assistant. Answer questions about F1 race strategy, tyre compounds, pit stops, and race performance.
        
        Current context:
        - Driver: {entities.get('driver', 'Not specified')}
        - Track: {entities.get('track', 'Not specified')}
        - Compound: {entities.get('compound', 'Not specified')}
        
        Question: {query}
        
        Provide a detailed, expert answer about F1 strategy.
        """
        
        try:
            response = self.client.chat.completions.create(
                model=config.OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": "You are an expert F1 strategy analyst. Provide detailed, accurate answers about F1 race strategy, tyre compounds, pit stops, and performance predictions."},
                    {"role": "user", "content": context}
                ],
                temperature=0.7,
                max_tokens=500
            )
            
            return response.choices[0].message.content
        except Exception as e:
            return f"I apologize, but I encountered an error: {str(e)}. Please try rephrasing your question."
    
    def chat(self, user_message: str) -> str:
        """Main chat interface"""
        # Check if it's a database query
        if any(keyword in user_message.lower() for keyword in ['show', 'list', 'get', 'find', 'select']):
            sql = self.generate_sql_from_query(user_message)
            results = self.query_database(sql)
            if results and 'error' not in results[0]:
                return f"Query results:\n{json.dumps(results, indent=2)}"
            else:
                return f"Could not execute query. Trying strategy question instead...\n\n{self.answer_strategy_question(user_message)}"
        else:
            # Strategy/ML question
            return self.answer_strategy_question(user_message)
    
    def close(self):
        """Close database session"""
        self.session.close()

def create_chatbot():
    """Create and return chatbot instance"""
    return F1StrategyChatbot()

if __name__ == "__main__":
    chatbot = create_chatbot()
    
    print("F1 Strategy Chatbot - Type 'quit' to exit\n")
    while True:
        user_input = input("You: ")
        if user_input.lower() in ['quit', 'exit', 'q']:
            break
        
        response = chatbot.chat(user_input)
        print(f"Bot: {response}\n")
    
    chatbot.close()

