# Quick Start Guide

## 🚀 Get Started in 5 Minutes

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 2: Set Up Environment

Create `.env` file:

```env
OPENAI_API_KEY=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
DATABASE_URL=sqlite:///f1_race_data.db
```

### Step 3: Initialize Database

```bash
python -c "from database.models import init_db; init_db()"
```

### Step 4: Collect Sample Data (Optional)

```bash
python scripts/collect_data.py --source ergast --year 2023
```

### Step 5: Train Models (Optional - for full functionality)

```bash
python scripts/train_all_models.py
```

### Step 6: Run Dashboard

```bash
streamlit run streamlit_app.py
```

Open http://localhost:8501 in your browser!

## 📝 Example Usage

### Predict Lap Time

```python
from ml_models.race_time_predictor import RaceTimePredictor

predictor = RaceTimePredictor()
predictor.load('models/race_time_predictor.pkl')

prediction = predictor.predict({
    'driver_name': 'VER',
    'track_name': 'Monaco',
    'compound': 'SOFT',
    'lap_number': 10,
    'stint_length': 20,
    'air_temperature': 25,
    'track_temperature': 35,
    'rainfall': 0
})

print(f"Predicted lap time: {prediction['predicted_lap_time']:.2f}s")
```

### Optimize Strategy

```python
from ml_models.pit_strategy_optimizer import optimize_pit_strategy

strategy = optimize_pit_strategy(
    driver_name='VER',
    track_name='Monaco',
    total_laps=58,
    available_compounds=['SOFT', 'MEDIUM', 'HARD']
)

print(f"Optimal strategy: {strategy['num_stops']}-stop")
print(f"Pit laps: {strategy['pit_laps']}")
```

### Use Chatbot

```python
from llm_integration.openai_chatbot import F1StrategyChatbot

chatbot = F1StrategyChatbot()
response = chatbot.chat("What is the best tyre for Verstappen in Suzuka?")
print(response)
```

## 🐳 Docker Quick Start

```bash
docker-compose up -d
```

Access dashboard at http://localhost:8501

## 🔧 Troubleshooting

**Issue**: Models not found
**Solution**: Train models first with `python scripts/train_all_models.py`

**Issue**: Database errors
**Solution**: Initialize database with `init_db()`

**Issue**: API key errors
**Solution**: Check `.env` file has correct `OPENAI_API_KEY`

**Issue**: Import errors
**Solution**: Ensure you're in the project root directory

## 📚 Next Steps

1. Read [README.md](README.md) for full documentation
2. Check [DEPLOYMENT.md](DEPLOYMENT.md) for deployment options
3. Review [PROJECT_REPORT.md](PROJECT_REPORT.md) for detailed methodology
4. Explore [ARCHITECTURE.md](ARCHITECTURE.md) for system design

## 💡 Tips

- Start with sample data before collecting full datasets
- Train models incrementally (one at a time) for debugging
- Use the Streamlit dashboard for interactive exploration
- Check logs in `logs/` directory for errors

