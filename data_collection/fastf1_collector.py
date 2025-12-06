"""
FastF1 data collection script
Collects race data, telemetry, and lap times from FastF1 library
"""
import fastf1
import pandas as pd
import numpy as np
from datetime import datetime
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.models import get_session, Driver, Track, Race, RaceResult, TelemetryData, TyreStint, WeatherSnapshot
import config

# Enable cache
fastf1.Cache.enable_cache(config.FASTF1_CACHE_DIR)

def collect_race_data(year, race_name=None, round_number=None):
    """
    Collect race data for a specific year and race
    
    Args:
        year: Race year (e.g., 2023)
        race_name: Optional race name (e.g., 'Monaco')
        round_number: Optional round number
    """
    session = get_session()
    
    try:
        # Get schedule
        schedule = fastf1.get_event_schedule(year)
        
        if race_name:
            event = schedule[schedule['EventName'] == race_name].iloc[0]
        elif round_number:
            event = schedule[schedule['RoundNumber'] == round_number].iloc[0]
        else:
            event = schedule.iloc[0]  # First race
        
        # Get race session
        race_session = fastf1.get_session(year, event['EventName'], 'R')
        race_session.load()
        
        # Store or update track
        track = session.query(Track).filter_by(name=event['Location']).first()
        if not track:
            track = Track(
                name=event['Location'],
                country=event['Country'],
                location=event['Location'],
                circuit_length=event.get('CircuitLength', None),
                track_type='permanent'  # Default, can be updated
            )
            session.add(track)
            session.commit()
        
        # Store or update race
        race = session.query(Race).filter_by(
            year=year,
            round_number=int(event['RoundNumber'])
        ).first()
        
        if not race:
            race = Race(
                year=year,
                round_number=int(event['RoundNumber']),
                track_id=track.id,
                race_name=event['EventName'],
                race_date=event['EventDate']
            )
            session.add(race)
            session.commit()
        
        # Collect results
        results = race_session.results
        for idx, result in results.iterrows():
            # Get or create driver
            driver = session.query(Driver).filter_by(
                driver_number=int(result['DriverNumber'])
            ).first()
            
            if not driver:
                driver = Driver(
                    driver_number=int(result['DriverNumber']),
                    name=result['Abbreviation'],
                    abbreviation=result['Abbreviation'],
                    team=result['TeamName']
                )
                session.add(driver)
                session.commit()
            
            # Store race result
            race_result = session.query(RaceResult).filter_by(
                race_id=race.id,
                driver_id=driver.id
            ).first()
            
            if not race_result:
                fastest_lap = result.get('FastestLapTime', None)
                fastest_lap_time = None
                if pd.notna(fastest_lap):
                    fastest_lap_time = fastest_lap.total_seconds()
                
                race_result = RaceResult(
                    race_id=race.id,
                    driver_id=driver.id,
                    position=int(result['Position']) if pd.notna(result['Position']) else None,
                    points=float(result['Points']) if pd.notna(result['Points']) else 0,
                    grid_position=int(result['GridPosition']) if pd.notna(result['GridPosition']) else None,
                    fastest_lap_time=fastest_lap_time,
                    status=result['Status'],
                    laps_completed=int(result['Laps']) if pd.notna(result['Laps']) else None
                )
                session.add(race_result)
        
        # Collect weather data
        if hasattr(race_session, 'weather_data') and race_session.weather_data is not None:
            weather_df = race_session.weather_data
            for idx, row in weather_df.iterrows():
                weather = WeatherSnapshot(
                    race_id=race.id,
                    track_id=track.id,
                    timestamp=row.get('Time', datetime.utcnow()),
                    air_temperature=float(row['AirTemp']) if pd.notna(row.get('AirTemp')) else None,
                    track_temperature=float(row['TrackTemp']) if pd.notna(row.get('TrackTemp')) else None,
                    humidity=float(row['Humidity']) if pd.notna(row.get('Humidity')) else None,
                    pressure=float(row['Pressure']) if pd.notna(row.get('Pressure')) else None,
                    wind_speed=float(row['WindSpeed']) if pd.notna(row.get('WindSpeed')) else None,
                    wind_direction=int(row['WindDirection']) if pd.notna(row.get('WindDirection')) else None,
                    rainfall=float(row['Rainfall']) if pd.notna(row.get('Rainfall')) else None
                )
                session.add(weather)
        
        # Collect lap times and telemetry for each driver
        for driver_abbr in race_session.drivers:
            try:
                driver_laps = race_session.laps.pick_driver(driver_abbr)
                driver_obj = session.query(Driver).filter_by(abbreviation=driver_abbr).first()
                
                if driver_obj and not driver_laps.empty:
                    for idx, lap in driver_laps.iterrows():
                        if pd.notna(lap['LapTime']):
                            telemetry = TelemetryData(
                                race_id=race.id,
                                driver_id=driver_obj.id,
                                lap_number=int(lap['LapNumber']),
                                lap_time=lap['LapTime'].total_seconds(),
                                compound=lap.get('Compound', None)
                            )
                            session.add(telemetry)
                    
                    # Collect tyre stint data
                    stints = driver_laps[['Driver', 'Stint', 'Compound', 'LapNumber']].groupby(['Driver', 'Stint', 'Compound'])
                    for (driver, stint, compound), group in stints:
                        if pd.notna(compound) and compound != 'nan':
                            stint_laps = group['LapNumber'].values
                            lap_times = driver_laps[driver_laps['LapNumber'].isin(stint_laps)]['LapTime']
                            valid_times = [t.total_seconds() for t in lap_times if pd.notna(t)]
                            
                            if valid_times:
                                avg_time = np.mean(valid_times)
                                degradation = 0
                                if len(valid_times) > 1:
                                    degradation = (valid_times[-1] - valid_times[0]) / len(valid_times)
                                
                                tyre_stint = TyreStint(
                                    race_id=race.id,
                                    driver_id=driver_obj.id,
                                    compound=str(compound),
                                    stint_start_lap=int(min(stint_laps)),
                                    stint_end_lap=int(max(stint_laps)),
                                    stint_length=len(stint_laps),
                                    average_lap_time=avg_time,
                                    degradation_rate=degradation
                                )
                                session.add(tyre_stint)
            except Exception as e:
                print(f"Error processing driver {driver_abbr}: {e}")
                continue
        
        session.commit()
        print(f"Successfully collected data for {event['EventName']} {year}")
        return race.id
        
    except Exception as e:
        session.rollback()
        print(f"Error collecting race data: {e}")
        raise
    finally:
        session.close()

def collect_multiple_races(year, start_round=1, end_round=None):
    """Collect data for multiple races in a season"""
    schedule = fastf1.get_event_schedule(year)
    
    if end_round is None:
        end_round = len(schedule)
    
    race_ids = []
    for round_num in range(start_round, min(end_round + 1, len(schedule) + 1)):
        try:
            race_id = collect_race_data(year, round_number=round_num)
            race_ids.append(race_id)
            print(f"Collected race {round_num}/{len(schedule)}")
        except Exception as e:
            print(f"Failed to collect race {round_num}: {e}")
            continue
    
    return race_ids

if __name__ == "__main__":
    # Example: Collect 2023 season data (first 5 races for testing)
    print("Collecting F1 race data...")
    collect_multiple_races(2023, start_round=1, end_round=5)

