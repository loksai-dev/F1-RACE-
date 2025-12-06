"""
Database models for F1 Race Performance & Strategy AI Analyzer
"""
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean, ForeignKey, Text, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
import config

Base = declarative_base()

class Driver(Base):
    """Driver information"""
    __tablename__ = 'drivers'
    
    id = Column(Integer, primary_key=True)
    driver_number = Column(Integer, unique=True, nullable=False)
    name = Column(String(100), nullable=False)
    abbreviation = Column(String(10))
    team = Column(String(100))
    nationality = Column(String(50))
    date_of_birth = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    race_results = relationship("RaceResult", back_populates="driver")
    telemetry_data = relationship("TelemetryData", back_populates="driver")
    tyre_stints = relationship("TyreStint", back_populates="driver")

class Track(Base):
    """Track information"""
    __tablename__ = 'tracks'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    country = Column(String(100))
    location = Column(String(100))
    latitude = Column(Float)
    longitude = Column(Float)
    circuit_length = Column(Float)  # in km
    number_of_laps = Column(Integer)
    track_type = Column(String(50))  # street, permanent, hybrid
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    races = relationship("Race", back_populates="track")
    weather_snapshots = relationship("WeatherSnapshot", back_populates="track")

class Race(Base):
    """Race information"""
    __tablename__ = 'races'
    
    id = Column(Integer, primary_key=True)
    year = Column(Integer, nullable=False)
    round_number = Column(Integer)
    track_id = Column(Integer, ForeignKey('tracks.id'))
    race_name = Column(String(200))
    race_date = Column(DateTime)
    race_time = Column(String(20))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    track = relationship("Track", back_populates="races")
    race_results = relationship("RaceResult", back_populates="race")
    weather_snapshots = relationship("WeatherSnapshot", back_populates="race")

class RaceResult(Base):
    """Race results"""
    __tablename__ = 'race_results'
    
    id = Column(Integer, primary_key=True)
    race_id = Column(Integer, ForeignKey('races.id'))
    driver_id = Column(Integer, ForeignKey('drivers.id'))
    position = Column(Integer)
    points = Column(Float)
    grid_position = Column(Integer)
    fastest_lap_time = Column(Float)  # in seconds
    fastest_lap_speed = Column(Float)  # in km/h
    status = Column(String(50))  # Finished, DNF, DSQ, etc.
    total_time = Column(Float)  # total race time in seconds
    laps_completed = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    race = relationship("Race", back_populates="race_results")
    driver = relationship("Driver", back_populates="race_results")

class TelemetryData(Base):
    """Race telemetry data"""
    __tablename__ = 'telemetry_data'
    
    id = Column(Integer, primary_key=True)
    race_id = Column(Integer, ForeignKey('races.id'))
    driver_id = Column(Integer, ForeignKey('drivers.id'))
    lap_number = Column(Integer)
    sector = Column(Integer)  # 1, 2, or 3
    lap_time = Column(Float)  # in seconds
    speed = Column(Float)  # in km/h
    throttle = Column(Float)  # 0-100
    brake = Column(Float)  # 0-100
    drs = Column(Boolean)
    gear = Column(Integer)
    rpm = Column(Integer)
    timestamp = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    driver = relationship("Driver", back_populates="telemetry_data")

class TyreStint(Base):
    """Tyre stint information"""
    __tablename__ = 'tyre_stints'
    
    id = Column(Integer, primary_key=True)
    race_id = Column(Integer, ForeignKey('races.id'))
    driver_id = Column(Integer, ForeignKey('drivers.id'))
    compound = Column(String(10))  # SOFT, MEDIUM, HARD, INTERMEDIATE, WET
    stint_start_lap = Column(Integer)
    stint_end_lap = Column(Integer)
    stint_length = Column(Integer)  # number of laps
    average_lap_time = Column(Float)
    degradation_rate = Column(Float)  # seconds per lap
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    driver = relationship("Driver", back_populates="tyre_stints")

class WeatherSnapshot(Base):
    """Weather data for races"""
    __tablename__ = 'weather_snapshots'
    
    id = Column(Integer, primary_key=True)
    race_id = Column(Integer, ForeignKey('races.id'))
    track_id = Column(Integer, ForeignKey('tracks.id'))
    timestamp = Column(DateTime)
    air_temperature = Column(Float)  # in Celsius
    track_temperature = Column(Float)  # in Celsius
    humidity = Column(Float)  # percentage
    pressure = Column(Float)  # in mbar
    wind_speed = Column(Float)  # in km/h
    wind_direction = Column(Integer)  # in degrees
    rainfall = Column(Float)  # in mm
    rain_probability = Column(Float)  # 0-100
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    race = relationship("Race", back_populates="weather_snapshots")
    track = relationship("Track", back_populates="weather_snapshots")

class Prediction(Base):
    """ML model predictions"""
    __tablename__ = 'predictions'
    
    id = Column(Integer, primary_key=True)
    model_type = Column(String(50))  # race_time, tyre_degradation, pit_strategy, risk
    race_id = Column(Integer, ForeignKey('races.id'))
    driver_id = Column(Integer, ForeignKey('drivers.id'))
    input_features = Column(JSON)  # Store input features as JSON
    prediction = Column(JSON)  # Store prediction results as JSON
    confidence = Column(Float)  # 0-1
    actual_value = Column(Float, nullable=True)  # For evaluation
    error = Column(Float, nullable=True)  # prediction - actual
    created_at = Column(DateTime, default=datetime.utcnow)

class StrategyRecommendation(Base):
    """Strategy recommendations"""
    __tablename__ = 'strategy_recommendations'
    
    id = Column(Integer, primary_key=True)
    race_id = Column(Integer, ForeignKey('races.id'))
    driver_id = Column(Integer, ForeignKey('drivers.id'))
    strategy_type = Column(String(50))  # one_stop, two_stop, three_stop
    pit_laps = Column(JSON)  # [lap1, lap2, ...]
    compound_sequence = Column(JSON)  # ["SOFT", "MEDIUM", "HARD"]
    estimated_total_time = Column(Float)
    confidence = Column(Float)
    reasoning = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

# Database initialization
def init_db():
    """Initialize database and create tables"""
    engine = create_engine(config.DATABASE_URL, echo=False)
    Base.metadata.create_all(engine)
    return engine

def get_session():
    """Get database session"""
    engine = init_db()
    Session = sessionmaker(bind=engine)
    return Session()

