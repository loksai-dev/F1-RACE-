# 🏎️ How to Run the F1 Project

## ✅ Quick Start (Easiest - Streamlit Dashboard)

**No Node.js required!**

1. **Double-click**: `start_streamlit.bat`
   OR
   ```bash
   streamlit run streamlit_app.py
   ```

2. **Open browser**: http://localhost:8501

That's it! You now have the full F1 dashboard running.

---

## 🚀 Full Stack (React + Flask API)

### Prerequisites

- ✅ Python 3.10+ (Already installed)
- ⚠️ Node.js (Need to install from https://nodejs.org/)

### Step 1: Start Backend API

**Option A - Double-click**: `start_backend.bat`

**Option B - Command line**:
```bash
python api/app.py
```

✅ Backend will run on: **http://localhost:5000**

### Step 2: Start React Frontend

**First time setup** (if Node.js is installed):
```bash
cd frontend
npm install
```

**Then start**:
- **Option A - Double-click**: `start_frontend.bat`
- **Option B - Command line**:
  ```bash
  cd frontend
  npm run dev
  ```

✅ Frontend will run on: **http://localhost:3000**

---

## 📋 What Each Component Does

### 1. Streamlit Dashboard (`streamlit_app.py`)
- **Port**: 8501
- **Features**: All-in-one dashboard with all features
- **Best for**: Quick start, no Node.js needed

### 2. Flask API (`api/app.py`)
- **Port**: 5000
- **Features**: REST API endpoints for predictions
- **Best for**: Backend for React frontend

### 3. React Frontend (`frontend/`)
- **Port**: 3000
- **Features**: Modern F1-themed UI
- **Best for**: Best user experience, requires Node.js

---

## 🎯 Recommended Setup

### For Quick Testing:
```bash
streamlit run streamlit_app.py
```
→ Open http://localhost:8501

### For Production/Development:
1. Terminal 1: `python api/app.py` (Backend)
2. Terminal 2: `cd frontend && npm run dev` (Frontend)
3. Open: http://localhost:3000

---

## 🔧 Troubleshooting

### Backend won't start?
```bash
# Install dependencies
pip install -r requirements.txt

# Initialize database
python -c "from database.models import init_db; init_db()"

# Try again
python api/app.py
```

### Frontend won't start?
1. **Install Node.js**: https://nodejs.org/
2. **Restart terminal** after installing
3. **Install dependencies**:
   ```bash
   cd frontend
   npm install
   ```

### Port already in use?
- Change port in `api/app.py` (line 174) or `frontend/vite.config.js`

---

## 📊 Current Status

- ✅ **Python**: Installed (3.10.11)
- ✅ **Flask**: Installed
- ✅ **Backend API**: Ready to run
- ✅ **Streamlit**: Ready to run
- ⚠️ **Node.js**: Not installed (needed for React frontend)

---

## 🎮 Next Steps

1. **Start Streamlit** (easiest):
   ```bash
   streamlit run streamlit_app.py
   ```

2. **Or install Node.js** and use React frontend for better UI

3. **Train models** (optional):
   ```bash
   python scripts/train_all_models.py
   ```

4. **Collect data** (optional):
   ```bash
   python scripts/collect_data.py
   ```

---

## 💡 Pro Tips

- Use **Streamlit** for quick demos and testing
- Use **React** for production and best user experience
- The **Flask API** works with both frontends
- All three can run simultaneously on different ports


