# 🚀 Quick Start Guide - F1 Race Performance & Strategy AI Analyzer

## Current Status

✅ **Backend API**: Flask API server is starting/running on port 5000
⚠️ **Frontend**: Node.js is not installed - React frontend cannot run yet

## Option 1: Use Streamlit Dashboard (No Node.js Required)

The easiest way to run the project right now is using the Streamlit dashboard:

```bash
# Install Python dependencies (if not already done)
pip install -r requirements.txt

# Run Streamlit dashboard
streamlit run streamlit_app.py
```

Then open: **http://localhost:8501**

## Option 2: Use React Frontend (Requires Node.js)

### Step 1: Install Node.js

Download and install Node.js from: https://nodejs.org/
- Choose LTS version (recommended)
- After installation, restart your terminal

### Step 2: Start Backend API

Open a terminal and run:

```bash
cd C:\Users\itslo\OneDrive\Documents\PROJECTS_RESUME\F1
python api/app.py
```

The API will run on: **http://localhost:5000**

### Step 3: Start React Frontend

Open a NEW terminal and run:

```bash
cd C:\Users\itslo\OneDrive\Documents\PROJECTS_RESUME\F1\frontend
npm install
npm run dev
```

The React app will run on: **http://localhost:3000**

## Quick Test

### Test Backend API

Open browser and go to: http://localhost:5000/health

You should see:
```json
{"status": "healthy", "models_loaded": {...}}
```

### Test Frontend

Open browser and go to: http://localhost:3000

You should see the F1-themed React dashboard.

## Troubleshooting

### Backend Issues

1. **Port 5000 already in use**: 
   - Change port in `api/app.py` (last line)
   - Or stop the process using port 5000

2. **Module not found errors**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Database errors**:
   ```bash
   python -c "from database.models import init_db; init_db()"
   ```

### Frontend Issues

1. **Node.js not found**:
   - Install Node.js from https://nodejs.org/
   - Restart terminal after installation

2. **npm install fails**:
   - Make sure you're in the `frontend` directory
   - Try: `npm install --legacy-peer-deps`

3. **Port 3000 already in use**:
   - Change port in `frontend/vite.config.js`

## What's Running?

- ✅ **Flask API**: http://localhost:5000
- ⚠️ **React Frontend**: Requires Node.js installation
- ✅ **Streamlit Dashboard**: Available (run `streamlit run streamlit_app.py`)

## Next Steps

1. **If you want React UI**: Install Node.js and follow Option 2
2. **If you want quick start**: Use Streamlit dashboard (Option 1)
3. **To train models**: Run `python scripts/train_all_models.py`
4. **To collect data**: Run `python scripts/collect_data.py`

## Need Help?

- Check `README.md` for full documentation
- Check `QUICKSTART.md` for detailed setup
- Check `DEPLOYMENT.md` for deployment options


