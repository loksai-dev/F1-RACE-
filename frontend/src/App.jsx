import React from 'react'
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'
import Navbar from './components/Navbar'
import F1Background from './components/F1Background'
import Home from './pages/Home'
import RaceTimePrediction from './pages/RaceTimePrediction'
import TyreDegradation from './pages/TyreDegradation'
import StrategyOptimizer from './pages/StrategyOptimizer'
import RiskDetection from './pages/RiskDetection'
import Chatbot from './pages/Chatbot'
import DataExplorer from './pages/DataExplorer'

function App() {
  return (
    <Router>
      <div className="min-h-screen bg-f1-dark f1-grid relative">
        <F1Background />
        <Navbar />
        <main className="pt-20 relative z-10">
          <Routes>
            <Route path="/" element={<Home />} />
            <Route path="/race-time" element={<RaceTimePrediction />} />
            <Route path="/tyre-degradation" element={<TyreDegradation />} />
            <Route path="/strategy" element={<StrategyOptimizer />} />
            <Route path="/risks" element={<RiskDetection />} />
            <Route path="/chatbot" element={<Chatbot />} />
            <Route path="/data" element={<DataExplorer />} />
          </Routes>
        </main>
      </div>
    </Router>
  )
}

export default App

