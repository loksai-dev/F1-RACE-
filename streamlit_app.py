"""
Streamlit Dashboard for F1 Race Performance & Strategy AI Analyzer
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
import sys
import os

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.models import get_session, Driver, Track, Race, RaceResult, TelemetryData, TyreStint, WeatherSnapshot
from ml_models.race_time_predictor import RaceTimePredictor
from ml_models.tyre_degradation import TyreDegradationModel
from ml_models.pit_strategy_optimizer import PitStrategyOptimizer
from ml_models.risk_detector import RiskDetector
from llm_integration.openai_chatbot import F1StrategyChatbot
import config

# Page configuration
st.set_page_config(
    page_title=config.STREAMLIT_TITLE,
    page_icon=config.STREAMLIT_PAGE_ICON,
    layout="wide"
)

# Initialize session state
if 'chatbot' not in st.session_state:
    st.session_state.chatbot = None
if 'models_loaded' not in st.session_state:
    st.session_state.models_loaded = False

@st.cache_resource
def load_models():
    """Load ML models"""
    models = {}
    
    try:
        race_time_model_path = config.MODELS_DIR / 'race_time_predictor.pkl'
        if race_time_model_path.exists():
            predictor = RaceTimePredictor()
            predictor.load(str(race_time_model_path))
            models['race_time'] = predictor
    except Exception as e:
        st.warning(f"Could not load race time model: {e}")
    
    try:
        tyre_model_path = config.MODELS_DIR / 'tyre_degradation.pkl'
        if tyre_model_path.exists():
            tyre_model = TyreDegradationModel()
            tyre_model.load(str(tyre_model_path))
            models['tyre'] = tyre_model
    except Exception as e:
        st.warning(f"Could not load tyre degradation model: {e}")
    
    try:
        risk_model_path = config.MODELS_DIR / 'risk_detector.pkl'
        if risk_model_path.exists():
            risk_detector = RiskDetector()
            risk_detector.load(str(risk_model_path))
            models['risk'] = risk_detector
    except Exception as e:
        st.warning(f"Could not load risk detector model: {e}")
    
    if 'race_time' in models:
        models['strategy'] = PitStrategyOptimizer(models['race_time'])
    
    return models

def get_drivers():
    """Get list of drivers"""
    session = get_session()
    try:
        drivers = session.query(Driver).all()
        return {f"{d.name} ({d.abbreviation})": d.name for d in drivers}
    finally:
        session.close()

def get_tracks():
    """Get list of tracks"""
    session = get_session()
    try:
        tracks = session.query(Track).all()
        return {t.name: t.name for t in tracks}
    finally:
        session.close()

def main():
    """Main Streamlit app"""
    st.title("🏎️ F1 Race Performance & Strategy AI Analyzer")
    st.markdown("---")
    
    # Sidebar navigation
    page = st.sidebar.selectbox(
        "Navigation",
        ["🏠 Home", "📊 Race Time Prediction", "🛞 Tyre Degradation", 
         "🎯 Strategy Optimizer", "⚠️ Risk Detection", "💬 Strategy Chatbot", "📈 Data Explorer"]
    )
    
    # Load models
    if not st.session_state.models_loaded:
        with st.spinner("Loading ML models..."):
            models = load_models()
            st.session_state.models = models
            st.session_state.models_loaded = True
    
    models = st.session_state.models
    
    # Route to appropriate page
    if page == "🏠 Home":
        show_home()
    elif page == "📊 Race Time Prediction":
        show_race_time_prediction(models.get('race_time'))
    elif page == "🛞 Tyre Degradation":
        show_tyre_degradation(models.get('tyre'))
    elif page == "🎯 Strategy Optimizer":
        show_strategy_optimizer(models.get('strategy'))
    elif page == "⚠️ Risk Detection":
        show_risk_detection(models.get('risk'))
    elif page == "💬 Strategy Chatbot":
        show_chatbot()
    elif page == "📈 Data Explorer":
        show_data_explorer()

def show_home():
    """Home page"""
    st.header("Welcome to F1 Race Performance & Strategy AI Analyzer")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Race Time Prediction", "✓", "ML Model Ready")
    with col2:
        st.metric("Tyre Degradation", "✓", "ML Model Ready")
    with col3:
        st.metric("Strategy Optimization", "✓", "ML Model Ready")
    
    st.markdown("---")
    
    st.subheader("Features")
    st.markdown("""
    - **Race Time Prediction**: Predict lap times based on tyre compound, stint length, driver, track, and weather
    - **Tyre Degradation Analysis**: Visualize and predict tyre degradation curves
    - **Pit Strategy Optimizer**: Find optimal pit stop strategies with compound selection
    - **Risk Detection**: Predict safety car probability, DNF risk, and rain effects
    - **AI Strategy Chatbot**: Ask natural language questions about F1 strategy
    - **Data Explorer**: Browse historical race data and telemetry
    """)
    
    st.subheader("Quick Start")
    st.markdown("""
    1. Navigate to **Race Time Prediction** to predict lap times
    2. Use **Strategy Optimizer** to find optimal pit strategies
    3. Check **Risk Detection** for race day risk assessment
    4. Chat with the **Strategy Chatbot** for strategy advice
    """)

def show_race_time_prediction(model):
    """Race time prediction page"""
    st.header("📊 Race Time Prediction")
    
    if model is None:
        st.warning("Race time prediction model not loaded. Please train the model first.")
        return
    
    col1, col2 = st.columns(2)
    
    with col1:
        drivers = get_drivers()
        driver = st.selectbox("Driver", list(drivers.keys()))
        driver_name = drivers[driver]
        
        tracks = get_tracks()
        track = st.selectbox("Track", list(tracks.keys()))
        track_name = tracks[track]
        
        compound = st.selectbox("Tyre Compound", ["SOFT", "MEDIUM", "HARD", "INTERMEDIATE", "WET"])
    
    with col2:
        lap_number = st.slider("Lap Number", 1, 70, 10)
        stint_length = st.slider("Stint Length", 5, 50, 20)
        air_temp = st.slider("Air Temperature (°C)", 15, 40, 25)
        track_temp = st.slider("Track Temperature (°C)", 20, 50, 35)
        rainfall = st.slider("Rainfall (mm)", 0.0, 10.0, 0.0)
    
    if st.button("Predict Lap Time"):
        features = {
            'driver_name': driver_name,
            'track_name': track_name,
            'compound': compound,
            'lap_number': lap_number,
            'stint_length': stint_length,
            'air_temperature': air_temp,
            'track_temperature': track_temp,
            'rainfall': rainfall
        }
        
        try:
            prediction = model.predict(features)
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Predicted Lap Time", f"{prediction['predicted_lap_time']:.2f}s")
            with col2:
                st.metric("Confidence", f"{prediction['confidence']:.0%}")
            with col3:
                st.metric("Confidence Interval", 
                         f"{prediction['confidence_interval_lower']:.2f}s - {prediction['confidence_interval_upper']:.2f}s")
            
            # Visualize prediction over multiple laps
            st.subheader("Lap Time Prediction Over Stint")
            laps = range(1, stint_length + 1)
            predictions = []
            
            for lap in laps:
                features['lap_number'] = lap
                pred = model.predict(features)
                predictions.append(pred['predicted_lap_time'])
            
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=list(laps),
                y=predictions,
                mode='lines+markers',
                name='Predicted Lap Time',
                line=dict(color='blue', width=2)
            ))
            fig.update_layout(
                title="Predicted Lap Times Over Stint",
                xaxis_title="Lap Number",
                yaxis_title="Lap Time (seconds)",
                hovermode='x unified'
            )
            st.plotly_chart(fig, use_container_width=True)
            
        except Exception as e:
            st.error(f"Error making prediction: {e}")

def show_tyre_degradation(model):
    """Tyre degradation page"""
    st.header("🛞 Tyre Degradation Analysis")
    
    if model is None:
        st.warning("Tyre degradation model not loaded. Please train the model first.")
        return
    
    col1, col2 = st.columns(2)
    
    with col1:
        compound = st.selectbox("Tyre Compound", ["SOFT", "MEDIUM", "HARD", "INTERMEDIATE", "WET"])
        stint_length = st.slider("Stint Length (laps)", 5, 50, 20)
        track_temp = st.slider("Track Temperature (°C)", 20, 50, 35)
    
    with col2:
        drivers = get_drivers()
        driver = st.selectbox("Driver (optional)", ["None"] + list(drivers.keys()))
        driver_name = drivers[driver] if driver != "None" else None
        
        tracks = get_tracks()
        track = st.selectbox("Track (optional)", ["None"] + list(tracks.keys()))
        track_name = tracks[track] if track != "None" else None
    
    if st.button("Analyze Degradation"):
        try:
            degradation = model.predict_degradation(
                compound=compound,
                stint_length=stint_length,
                driver_name=driver_name,
                track_name=track_name,
                track_temperature=track_temp
            )
            
            st.metric("Degradation Rate", f"{degradation['degradation_rate']:.3f} s/lap")
            
            # Plot degradation curve
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=degradation['laps'],
                y=degradation['predicted_times'],
                mode='lines+markers',
                name=f'{compound} Degradation',
                line=dict(color='red', width=2)
            ))
            fig.update_layout(
                title=f"Tyre Degradation Curve - {compound}",
                xaxis_title="Lap Number",
                yaxis_title="Predicted Lap Time (seconds)",
                hovermode='x unified'
            )
            st.plotly_chart(fig, use_container_width=True)
            
            # Show degradation statistics
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Base Time", f"{degradation['base_time']:.2f}s")
            with col2:
                time_diff = degradation['predicted_times'][-1] - degradation['predicted_times'][0]
                st.metric("Total Degradation", f"{time_diff:.2f}s")
            with col3:
                avg_degradation = time_diff / len(degradation['laps'])
                st.metric("Avg Degradation/Lap", f"{avg_degradation:.3f}s")
            
        except Exception as e:
            st.error(f"Error analyzing degradation: {e}")

def show_strategy_optimizer(model):
    """Strategy optimizer page"""
    st.header("🎯 Pit Strategy Optimizer")
    
    if model is None:
        st.warning("Strategy optimizer not available. Race time prediction model required.")
        return
    
    col1, col2 = st.columns(2)
    
    with col1:
        drivers = get_drivers()
        driver = st.selectbox("Driver", list(drivers.keys()))
        driver_name = drivers[driver]
        
        tracks = get_tracks()
        track = st.selectbox("Track", list(tracks.keys()))
        track_name = tracks[track]
        
        total_laps = st.slider("Total Race Laps", 30, 80, 58)
    
    with col2:
        available_compounds = st.multiselect(
            "Available Compounds",
            ["SOFT", "MEDIUM", "HARD", "INTERMEDIATE", "WET"],
            default=["SOFT", "MEDIUM", "HARD"]
        )
        track_temp = st.slider("Track Temperature (°C)", 20, 50, 35)
        rainfall = st.slider("Rainfall (mm)", 0.0, 10.0, 0.0)
    
    if st.button("Optimize Strategy"):
        if not available_compounds:
            st.error("Please select at least one tyre compound.")
            return
        
        try:
            strategy = model.optimize_strategy(
                total_laps=total_laps,
                available_compounds=available_compounds,
                driver_name=driver_name,
                track_name=track_name,
                track_temperature=track_temp,
                rainfall=rainfall
            )
            
            if strategy:
                st.success("Optimal Strategy Found!")
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Number of Stops", strategy['num_stops'])
                with col2:
                    st.metric("Estimated Total Time", f"{strategy['estimated_time']:.1f}s")
                with col3:
                    st.metric("Confidence", f"{strategy.get('confidence', 0.75):.0%}")
                
                st.subheader("Strategy Details")
                st.write(f"**Pit Laps:** {strategy['pit_laps']}")
                st.write(f"**Compounds:** {' → '.join(strategy['compounds'])}")
                st.write(f"**Stint Lengths:** {strategy['stint_lengths']}")
                
                # Visualize strategy
                simulation = model.simulate_strategy(
                    strategy, total_laps, driver_name, track_name, track_temp, rainfall
                )
                
                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=simulation['laps'],
                    y=simulation['lap_times'],
                    mode='lines+markers',
                    name='Lap Times',
                    line=dict(color='blue', width=2),
                    marker=dict(size=4)
                ))
                
                # Add compound color coding
                for i, (lap, compound) in enumerate(zip(simulation['laps'], simulation['compounds'])):
                    color_map = {
                        'SOFT': 'red',
                        'MEDIUM': 'yellow',
                        'HARD': 'white',
                        'INTERMEDIATE': 'green',
                        'WET': 'blue'
                    }
                    fig.add_vline(
                        x=lap if i == 0 or simulation['compounds'][i-1] != compound else None,
                        line_dash="dash",
                        line_color=color_map.get(compound, 'gray'),
                        annotation_text=compound if i == 0 or simulation['compounds'][i-1] != compound else None
                    )
                
                fig.update_layout(
                    title="Strategy Simulation - Lap Times",
                    xaxis_title="Lap Number",
                    yaxis_title="Lap Time (seconds)",
                    hovermode='x unified'
                )
                st.plotly_chart(fig, use_container_width=True)
                
            else:
                st.error("Could not find optimal strategy. Please try different parameters.")
                
        except Exception as e:
            st.error(f"Error optimizing strategy: {e}")

def show_risk_detection(model):
    """Risk detection page"""
    st.header("⚠️ Risk Detection")
    
    if model is None:
        st.warning("Risk detection model not loaded. Please train the model first.")
        return
    
    col1, col2 = st.columns(2)
    
    with col1:
        tracks = get_tracks()
        track = st.selectbox("Track", list(tracks.keys()))
        track_name = tracks[track]
        
        year = st.slider("Year", 2020, 2024, 2023)
    
    with col2:
        rainfall = st.slider("Rainfall (mm)", 0.0, 10.0, 0.0)
        humidity = st.slider("Humidity (%)", 30, 100, 50)
        air_temp = st.slider("Air Temperature (°C)", 15, 40, 25)
        track_temp = st.slider("Track Temperature (°C)", 20, 50, 35)
        pressure = st.slider("Pressure (mbar)", 980, 1040, 1013)
    
    if st.button("Assess Risks"):
        try:
            risks = model.predict_risks(
                track_name=track_name,
                year=year,
                rainfall=rainfall,
                humidity=humidity,
                air_temperature=air_temp,
                track_temperature=track_temp,
                pressure=pressure
            )
            
            # Display risk metrics
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Safety Car Risk", f"{risks['safety_car']:.1%}")
            with col2:
                st.metric("DNF Risk", f"{risks['dnf']:.1%}")
            with col3:
                st.metric("Rain Risk", f"{risks['rain_risk']:.1%}")
            with col4:
                st.metric("Mechanical Failure", f"{risks['mechanical_failure']:.1%}")
            
            # Visualize risks
            risk_names = list(risks.keys())
            risk_values = [risks[k] for k in risk_names]
            
            fig = go.Figure(data=[
                go.Bar(
                    x=risk_names,
                    y=risk_values,
                    marker_color=['red' if v > 0.2 else 'orange' if v > 0.1 else 'green' for v in risk_values]
                )
            ])
            fig.update_layout(
                title="Risk Assessment",
                xaxis_title="Risk Type",
                yaxis_title="Probability",
                yaxis=dict(tickformat='.0%')
            )
            st.plotly_chart(fig, use_container_width=True)
            
        except Exception as e:
            st.error(f"Error assessing risks: {e}")

def show_chatbot():
    """Strategy chatbot page"""
    st.header("💬 F1 Strategy Chatbot")
    
    if st.session_state.chatbot is None:
        try:
            st.session_state.chatbot = F1StrategyChatbot()
        except Exception as e:
            st.error(f"Could not initialize chatbot: {e}")
            return
    
    chatbot = st.session_state.chatbot
    
    # Chat history
    if "messages" not in st.session_state:
        st.session_state.messages = []
    
    # Display chat history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    
    # Chat input
    if prompt := st.chat_input("Ask about F1 strategy, tyre compounds, pit stops, etc."):
        # Add user message
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Get bot response
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                response = chatbot.chat(prompt)
                st.markdown(response)
                st.session_state.messages.append({"role": "assistant", "content": response})

def show_data_explorer():
    """Data explorer page"""
    st.header("📈 Data Explorer")
    
    session = get_session()
    
    try:
        tab1, tab2, tab3 = st.tabs(["Drivers", "Races", "Telemetry"])
        
        with tab1:
            st.subheader("Drivers")
            drivers = session.query(Driver).all()
            if drivers:
                df = pd.DataFrame([{
                    'Name': d.name,
                    'Abbreviation': d.abbreviation,
                    'Team': d.team,
                    'Number': d.driver_number
                } for d in drivers])
                st.dataframe(df, use_container_width=True)
        
        with tab2:
            st.subheader("Races")
            races = session.query(Race, Track).join(Track).limit(100).all()
            if races:
                df = pd.DataFrame([{
                    'Year': r[0].year,
                    'Round': r[0].round_number,
                    'Race Name': r[0].race_name,
                    'Track': r[1].name,
                    'Date': r[0].race_date
                } for r in races])
                st.dataframe(df, use_container_width=True)
        
        with tab3:
            st.subheader("Telemetry Data")
            st.info("Telemetry data can be uploaded and explored here. Feature coming soon!")
    
    finally:
        session.close()

if __name__ == "__main__":
    main()

