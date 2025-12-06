"""
Ergast API data collection script
Collects historical F1 data from Ergast API (free, no API key required)
"""
import requests
import pandas as pd
from datetime import datetime
import time
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.models import get_session, Driver, Track, Race, RaceResult
import config

def fetch_ergast_data(endpoint, limit=1000, offset=0):
    """
    Fetch data from Ergast API
    
    Args:
        endpoint: API endpoint (e.g., 'drivers', 'races', 'results')
        limit: Number of results per page
        offset: Offset for pagination
    """
    url = f"{config.ERGAST_API_URL}/{endpoint}.json"
    params = {'limit': limit, 'offset': offset}
    
    try:
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        data = response.json()
        
        if 'MRData' in data and endpoint in data['MRData']:
            return data['MRData'][endpoint]
        return []
    except Exception as e:
        print(f"Error fetching {endpoint}: {e}")
        return []

def collect_drivers():
    """Collect all drivers from Ergast API"""
    session = get_session()
    
    try:
        drivers_data = fetch_ergast_data('drivers', limit=1000)
        
        for driver_data in drivers_data:
            driver_info = driver_data.get('Driver', {})
            permanent_number = driver_info.get('permanentNumber')
            
            if permanent_number:
                driver = session.query(Driver).filter_by(
                    driver_number=int(permanent_number)
                ).first()
                
                if not driver:
                    # Parse date of birth
                    dob = None
                    if driver_info.get('dateOfBirth'):
                        try:
                            dob = datetime.strptime(driver_info['dateOfBirth'], '%Y-%m-%d')
                        except:
                            pass
                    
                    driver = Driver(
                        driver_number=int(permanent_number),
                        name=f"{driver_info.get('givenName', '')} {driver_info.get('familyName', '')}",
                        abbreviation=driver_info.get('code', ''),
                        nationality=driver_info.get('nationality', ''),
                        date_of_birth=dob
                    )
                    session.add(driver)
        
        session.commit()
        print(f"Collected {len(drivers_data)} drivers")
        
    except Exception as e:
        session.rollback()
        print(f"Error collecting drivers: {e}")
        raise
    finally:
        session.close()

def collect_races(year_start=2020, year_end=2023):
    """Collect race information for specified years"""
    session = get_session()
    
    try:
        for year in range(year_start, year_end + 1):
            races_data = fetch_ergast_data(f'{year}/races', limit=100)
            
            for race_data in races_data:
                race_info = race_data.get('Race', {})
                round_num = int(race_info.get('round', 0))
                
                # Check if race already exists
                existing_race = session.query(Race).filter_by(
                    year=year,
                    round_number=round_num
                ).first()
                
                if not existing_race:
                    # Get or create track
                    circuit = race_info.get('Circuit', {})
                    location = circuit.get('Location', {})
                    
                    track = session.query(Track).filter_by(
                        name=circuit.get('circuitName', '')
                    ).first()
                    
                    if not track:
                        track = Track(
                            name=circuit.get('circuitName', ''),
                            country=location.get('country', ''),
                            location=location.get('locality', ''),
                            latitude=float(location.get('lat', 0)) if location.get('lat') else None,
                            longitude=float(location.get('long', 0)) if location.get('long') else None
                        )
                        session.add(track)
                        session.flush()
                    
                    # Parse race date
                    race_date = None
                    if race_info.get('date'):
                        try:
                            race_date = datetime.strptime(race_info['date'], '%Y-%m-%d')
                        except:
                            pass
                    
                    race = Race(
                        year=year,
                        round_number=round_num,
                        track_id=track.id,
                        race_name=race_info.get('raceName', ''),
                        race_date=race_date,
                        race_time=race_info.get('time', '')
                    )
                    session.add(race)
            
            session.commit()
            print(f"Collected races for {year}")
            time.sleep(1)  # Be respectful to API
        
    except Exception as e:
        session.rollback()
        print(f"Error collecting races: {e}")
        raise
    finally:
        session.close()

def collect_race_results(year_start=2020, year_end=2023):
    """Collect race results for specified years"""
    session = get_session()
    
    try:
        for year in range(year_start, year_end + 1):
            results_data = fetch_ergast_data(f'{year}/results', limit=1000)
            
            for result_data in results_data:
                race_info = result_data.get('Race', {})
                round_num = int(race_info.get('round', 0))
                
                race = session.query(Race).filter_by(
                    year=year,
                    round_number=round_num
                ).first()
                
                if not race:
                    continue
                
                driver_info = result_data.get('Driver', {})
                permanent_number = driver_info.get('permanentNumber')
                
                if not permanent_number:
                    continue
                
                driver = session.query(Driver).filter_by(
                    driver_number=int(permanent_number)
                ).first()
                
                if not driver:
                    continue
                
                # Check if result already exists
                existing_result = session.query(RaceResult).filter_by(
                    race_id=race.id,
                    driver_id=driver.id
                ).first()
                
                if not existing_result:
                    result_info = result_data.get('Result', {})
                    fastest_lap = result_data.get('FastestLap', {})
                    
                    fastest_lap_time = None
                    if fastest_lap.get('Time', {}).get('time'):
                        time_str = fastest_lap['Time']['time']
                        try:
                            parts = time_str.split(':')
                            if len(parts) == 2:
                                minutes, seconds = parts
                                fastest_lap_time = int(minutes) * 60 + float(seconds)
                        except:
                            pass
                    
                    race_result = RaceResult(
                        race_id=race.id,
                        driver_id=driver.id,
                        position=int(result_info.get('position', 0)) if result_info.get('position') else None,
                        points=float(result_info.get('points', 0)) if result_info.get('points') else 0,
                        grid_position=int(result_info.get('grid', 0)) if result_info.get('grid') else None,
                        fastest_lap_time=fastest_lap_time,
                        fastest_lap_speed=float(fastest_lap.get('AverageSpeed', {}).get('speed', 0)) if fastest_lap.get('AverageSpeed', {}).get('speed') else None,
                        status=result_info.get('status', ''),
                        laps_completed=int(result_info.get('laps', 0)) if result_info.get('laps') else None
                    )
                    session.add(race_result)
            
            session.commit()
            print(f"Collected results for {year}")
            time.sleep(1)
        
    except Exception as e:
        session.rollback()
        print(f"Error collecting race results: {e}")
        raise
    finally:
        session.close()

if __name__ == "__main__":
    print("Collecting data from Ergast API...")
    collect_drivers()
    collect_races(2020, 2023)
    collect_race_results(2020, 2023)
    print("Data collection complete!")

