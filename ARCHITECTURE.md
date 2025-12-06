# System Architecture

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         User Interface                           │
│  ┌──────────────────────┐      ┌──────────────────────────────┐  │
│  │  Streamlit Dashboard │      │      REST API (Flask)        │  │
│  │  - Visualizations    │      │  - /api/predict/lap-time    │  │
│  │  - Interactive UI    │      │  - /api/optimize/strategy  │  │
│  │  - Chatbot           │      │  - /api/predict/risks       │  │
│  └──────────┬───────────┘      └──────────────┬───────────────┘  │
└─────────────┼──────────────────────────────────┼─────────────────┘
              │                                  │
┌─────────────▼──────────────────────────────────▼─────────────────┐
│                      Application Layer                           │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────┐  │
│  │  ML Models       │  │  LLM Integration │  │  Evaluation  │  │
│  │                  │  │                  │  │              │  │
│  │  - Race Time     │  │  - OpenAI GPT    │  │  - Metrics   │  │
│  │  - Tyre Deg.     │  │  - Query Parser  │  │  - CV        │  │
│  │  - Strategy      │  │  - SQL Gen       │  │  - Plots     │  │
│  │  - Risk          │  │  - Chatbot       │  │              │  │
│  └──────────────────┘  └──────────────────┘  └──────────────┘  │
└─────────────┬──────────────────────────────────┬───────────────┘
              │                                  │
┌─────────────▼──────────────────────────────────▼─────────────────┐
│                      Data Layer                                  │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────┐  │
│  │  Database        │  │  Data Collection │  │  Model Store │  │
│  │  (SQLite/PG)     │  │                  │  │              │  │
│  │                  │  │  - FastF1       │  │  - .pkl      │  │
│  │  - Drivers       │  │  - Ergast API    │  │  - .joblib   │  │
│  │  - Races         │  │  - Weather API   │  │              │  │
│  │  - Telemetry     │  │                  │  │              │  │
│  │  - Predictions   │  │                  │  │              │  │
│  └──────────────────┘  └──────────────────┘  └──────────────┘  │
└──────────────────────────────────────────────────────────────────┘
```

## Data Flow

### 1. Data Collection Flow

```
External APIs → Data Collectors → Database
     │              │                  │
     │              │                  │
  FastF1      fastf1_collector.py   SQLite/PostgreSQL
  Ergast      ergast_collector.py
  Weather     (future)
```

### 2. Model Training Flow

```
Database → Feature Engineering → Model Training → Model Evaluation → Model Storage
    │              │                    │                │                 │
    │              │                    │                │                 │
  Query      prepare_features()    train()         evaluate_model()    models/
```

### 3. Prediction Flow

```
User Input → Feature Extraction → Model Inference → Post-processing → Response
     │              │                   │                 │               │
     │              │                   │                 │               │
  Dashboard    Feature Dict      model.predict()    Format Result    Display/API
```

### 4. Strategy Optimization Flow

```
User Parameters → Strategy Generator → Time Calculation → Optimization → Recommendation
       │                  │                   │                  │              │
       │                  │                   │                  │              │
  Driver/Track      Candidate Strategies  Race Time Model    Select Best    Display Strategy
```

## Component Details

### ML Models Component

```
ml_models/
├── race_time_predictor.py
│   ├── RaceTimePredictor class
│   ├── prepare_features()
│   ├── train()
│   └── predict()
│
├── tyre_degradation.py
│   ├── TyreDegradationModel class
│   ├── fit_degradation_curve()
│   └── predict_degradation()
│
├── pit_strategy_optimizer.py
│   ├── PitStrategyOptimizer class
│   ├── optimize_strategy()
│   └── simulate_strategy()
│
└── risk_detector.py
    ├── RiskDetector class
    └── predict_risks()
```

### LLM Integration Component

```
llm_integration/
└── openai_chatbot.py
    ├── F1StrategyChatbot class
    ├── extract_entities()
    ├── generate_sql_from_query()
    ├── answer_strategy_question()
    └── chat()
```

### Database Schema

```
drivers (1) ──< (many) race_results
drivers (1) ──< (many) telemetry_data
drivers (1) ──< (many) tyre_stints

tracks (1) ──< (many) races
tracks (1) ──< (many) weather_snapshots

races (1) ──< (many) race_results
races (1) ──< (many) telemetry_data
races (1) ──< (many) tyre_stints
races (1) ──< (many) weather_snapshots
races (1) ──< (many) predictions
races (1) ──< (many) strategy_recommendations
```

## Deployment Architecture

### Docker Deployment

```
┌─────────────────────────────────────┐
│         Docker Container            │
│  ┌───────────────────────────────┐  │
│  │      Streamlit App            │  │
│  │  (Port 8501)                  │  │
│  └───────────────────────────────┘  │
│  ┌───────────────────────────────┐  │
│  │      Flask API                │  │
│  │  (Port 5000)                   │  │
│  └───────────────────────────────┘  │
│  ┌───────────────────────────────┐  │
│  │      ML Models                │  │
│  │  (Loaded from /models)        │  │
│  └───────────────────────────────┘  │
│  ┌───────────────────────────────┐  │
│  │      Database                 │  │
│  │  (SQLite in /data)            │  │
│  └───────────────────────────────┘  │
└─────────────────────────────────────┘
```

### Cloud Deployment (Render/Railway)

```
Internet → Load Balancer → Application Instance
                              │
                              ├── Streamlit Dashboard
                              ├── Flask API
                              ├── ML Models
                              └── Database
```

## Security Architecture

```
User → HTTPS → Application → Authentication → Authorization → Resource Access
                                    │
                                    └── API Key Validation (OpenAI)
```

## Monitoring & Logging

```
Application → Logging → Log Files → Monitoring Dashboard
     │           │
     │           └── Error Tracking
     │
     └── Health Checks → /health endpoint
```

## Scalability Considerations

1. **Horizontal Scaling**: Multiple application instances behind load balancer
2. **Database Scaling**: PostgreSQL with read replicas
3. **Model Caching**: Cache predictions for common queries
4. **API Rate Limiting**: Prevent abuse
5. **Async Processing**: Background tasks for data collection

