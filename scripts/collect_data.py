"""
Script to collect F1 data from various sources
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data_collection.fastf1_collector import collect_multiple_races, collect_race_data
from data_collection.ergast_collector import collect_drivers, collect_races, collect_race_results
from database.models import init_db
import argparse

def main():
    """Collect data from all sources"""
    parser = argparse.ArgumentParser(description='Collect F1 race data')
    parser.add_argument('--source', choices=['fastf1', 'ergast', 'all'], default='all',
                       help='Data source to use')
    parser.add_argument('--year', type=int, default=2023,
                       help='Year to collect data for')
    parser.add_argument('--rounds', type=int, nargs=2, metavar=('START', 'END'),
                       help='Round range to collect (e.g., 1 5)')
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("F1 Data Collection")
    print("=" * 60)
    
    # Initialize database
    print("\nInitializing database...")
    init_db()
    
    if args.source in ['ergast', 'all']:
        print("\nCollecting data from Ergast API...")
        try:
            collect_drivers()
            collect_races(2020, args.year)
            collect_race_results(2020, args.year)
        except Exception as e:
            print(f"Error collecting from Ergast: {e}")
    
    if args.source in ['fastf1', 'all']:
        print("\nCollecting data from FastF1...")
        try:
            if args.rounds:
                collect_multiple_races(args.year, args.rounds[0], args.rounds[1])
            else:
                collect_multiple_races(args.year, start_round=1, end_round=5)
        except Exception as e:
            print(f"Error collecting from FastF1: {e}")
    
    print("\n" + "=" * 60)
    print("Data Collection Complete!")
    print("=" * 60)

if __name__ == "__main__":
    main()

