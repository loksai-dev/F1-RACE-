"""
Setup script for F1 Race Performance & Strategy AI Analyzer
"""
import os
import sys
from pathlib import Path

def create_directories():
    """Create necessary directories"""
    directories = [
        'data',
        'cache',
        'models',
        'logs',
        'evaluation/plots',
        'api'
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"[OK] Created directory: {directory}")

def check_environment():
    """Check if .env file exists"""
    if not Path('.env').exists():
        print("⚠ Warning: .env file not found")
        print("Creating .env.example...")
        
        env_content = """# OpenAI API Key (or Skylark API)
OPENAI_API_KEY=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

# Database Configuration
DATABASE_URL=sqlite:///f1_race_data.db
# For PostgreSQL, use: postgresql://user:password@localhost:5432/f1_db

# FastF1 Cache Directory
FASTF1_CACHE_DIR=./cache

# Ergast API (Free, no key needed)
ERGAST_API_URL=http://ergast.com/api/f1
"""
        
        with open('.env', 'w') as f:
            f.write(env_content)
        print("✓ Created .env file. Please update OPENAI_API_KEY if needed.")
    else:
        print("[OK] .env file exists")

def initialize_database():
    """Initialize database"""
    try:
        from database.models import init_db
        print("Initializing database...")
        init_db()
        print("[OK] Database initialized")
    except Exception as e:
        print(f"⚠ Error initializing database: {e}")

def main():
    """Main setup function"""
    print("=" * 60)
    print("F1 Race Performance & Strategy AI Analyzer - Setup")
    print("=" * 60)
    print()
    
    print("1. Creating directories...")
    create_directories()
    print()
    
    print("2. Checking environment...")
    check_environment()
    print()
    
    print("3. Initializing database...")
    initialize_database()
    print()
    
    print("=" * 60)
    print("Setup Complete!")
    print("=" * 60)
    print()
    print("Next steps:")
    print("1. Install dependencies: pip install -r requirements.txt")
    print("2. Collect data: python scripts/collect_data.py")
    print("3. Train models: python scripts/train_all_models.py")
    print("4. Run dashboard: streamlit run streamlit_app.py")
    print()

if __name__ == "__main__":
    main()

