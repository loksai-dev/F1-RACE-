# Deployment Guide

## Quick Start

### Local Development

1. Install dependencies: `pip install -r requirements.txt`
2. Set up environment variables in `.env`
3. Initialize database: `python -c "from database.models import init_db; init_db()"`
4. Collect data: `python scripts/collect_data.py`
5. Train models: `python scripts/train_all_models.py`
6. Run dashboard: `streamlit run streamlit_app.py`

## Docker Deployment

### Build and Run

```bash
docker build -t f1-analyzer .
docker run -d -p 8501:8501 \
  -e OPENAI_API_KEY=your_key \
  -v $(pwd)/data:/app/data \
  -v $(pwd)/models:/app/models \
  f1-analyzer
```

### Docker Compose

```bash
docker-compose up -d
```

## Cloud Deployment

### Render

1. Connect GitHub repository
2. Set build command: `pip install -r requirements.txt`
3. Set start command: `streamlit run streamlit_app.py --server.port=$PORT`
4. Add environment variables:
   - `OPENAI_API_KEY`
   - `DATABASE_URL`
   - `FASTF1_CACHE_DIR`

### Railway

1. Connect GitHub repository
2. Railway auto-detects Python
3. Add environment variables
4. Deploy

### AWS (Elastic Beanstalk)

1. Install EB CLI: `pip install awsebcli`
2. Initialize: `eb init`
3. Create environment: `eb create`
4. Deploy: `eb deploy`

### AWS (ECS/Fargate)

1. Build Docker image
2. Push to ECR
3. Create ECS task definition
4. Deploy service

## Environment Variables

Required:
- `OPENAI_API_KEY`: OpenAI or Skylark API key

Optional:
- `DATABASE_URL`: Database connection string (default: SQLite)
- `FASTF1_CACHE_DIR`: Cache directory path
- `OPENAI_MODEL`: GPT model to use (default: gpt-4)

## Database Setup

### SQLite (Default)

No setup required. Database file created automatically.

### PostgreSQL

1. Install PostgreSQL
2. Create database: `CREATE DATABASE f1_db;`
3. Set `DATABASE_URL=postgresql://user:password@localhost:5432/f1_db`
4. Run migrations: `python -c "from database.models import init_db; init_db()"`

## API Deployment

### Standalone Flask API

```bash
cd api
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### With Nginx

1. Configure Nginx reverse proxy
2. Use Gunicorn as WSGI server
3. Set up SSL with Let's Encrypt

## Monitoring

### Health Checks

- Streamlit: `http://localhost:8501/_stcore/health`
- API: `http://localhost:5000/health`

### Logging

Logs stored in `logs/` directory. Configure log rotation in production.

## Cron Jobs

### Data Collection

```bash
# Update data daily at 2 AM
0 2 * * * cd /path/to/F1 && python scripts/collect_data.py --source all --year 2023
```

### Model Retraining

```bash
# Retrain models weekly
0 3 * * 0 cd /path/to/F1 && python scripts/train_all_models.py
```

## Scaling

### Horizontal Scaling

- Use load balancer (Nginx, AWS ALB)
- Multiple Streamlit instances
- Shared database (PostgreSQL)

### Vertical Scaling

- Increase container resources
- Use GPU for model inference (if applicable)
- Optimize database queries

## Security

1. Never commit `.env` file
2. Use secrets management (AWS Secrets Manager, etc.)
3. Enable HTTPS in production
4. Set up rate limiting for API
5. Use authentication for sensitive endpoints

## Troubleshooting

### Common Issues

1. **Model not found**: Train models first with `python scripts/train_all_models.py`
2. **Database errors**: Initialize database with `init_db()`
3. **API key errors**: Check `.env` file and environment variables
4. **Port conflicts**: Change port in Docker or Streamlit config

### Logs

Check logs in `logs/` directory or container logs:

```bash
docker logs f1-analyzer
```

