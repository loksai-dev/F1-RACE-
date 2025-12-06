import React, { useState, useEffect } from 'react'
import { AlertTriangle, Shield, Droplets, Wrench, TrendingUp } from 'lucide-react'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts'
import axios from 'axios'
import { motion } from 'framer-motion'

const RiskDetection = () => {
  const [tracks, setTracks] = useState([])
  const [loading, setLoading] = useState(false)
  const [risks, setRisks] = useState(null)

  const [formData, setFormData] = useState({
    track_name: 'Monaco',
    year: 2023,
    rainfall: 0,
    humidity: 50,
    air_temperature: 25,
    track_temperature: 35,
    pressure: 1013
  })

  useEffect(() => {
    fetchTracks()
  }, [])

  const fetchTracks = async () => {
    try {
      const response = await axios.get('/api/tracks')
      setTracks(response.data)
    } catch (error) {
      console.error('Error fetching tracks:', error)
    }
  }

  const handleAssess = async () => {
    setLoading(true)
    try {
      const response = await axios.post('/api/predict/risks', formData)
      setRisks(response.data)
    } catch (error) {
      console.error('Error assessing risks:', error)
      alert('Error assessing risks. Please check if the API is running.')
    } finally {
      setLoading(false)
    }
  }

  const riskData = risks ? [
    { name: 'Safety Car', value: risks.safety_car, color: '#E10600' },
    { name: 'DNF', value: risks.dnf, color: '#FF6600' },
    { name: 'Rain Risk', value: risks.rain_risk, color: '#0066CC' },
    { name: 'Mechanical', value: risks.mechanical_failure, color: '#FFD700' }
  ] : []

  const getRiskLevel = (value) => {
    if (value > 0.3) return { level: 'High', color: 'text-f1-red' }
    if (value > 0.15) return { level: 'Medium', color: 'text-f1-orange' }
    return { level: 'Low', color: 'text-f1-yellow' }
  }

  return (
    <div className="min-h-screen py-8">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="mb-8"
        >
          <h1 className="text-4xl font-bold text-white mb-2 flex items-center">
            <AlertTriangle className="w-10 h-10 mr-3 text-f1-red" />
            Risk Detection
          </h1>
          <p className="text-gray-400">Assess race risks including safety car, DNF, and weather effects</p>
        </motion.div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Input Form */}
          <div className="lg:col-span-1">
            <div className="card-f1 bg-f1-gray/50 p-6 rounded-xl">
              <h2 className="text-2xl font-bold text-white mb-6">Parameters</h2>
              
              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-300 mb-2">Track</label>
                  <select
                    value={formData.track_name}
                    onChange={(e) => setFormData({ ...formData, track_name: e.target.value })}
                    className="input-f1 w-full px-4 py-2 rounded-lg"
                  >
                    {tracks.map((track) => (
                      <option key={track.id} value={track.name}>
                        {track.name}
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-300 mb-2">Year</label>
                  <input
                    type="number"
                    min="2020"
                    max="2024"
                    value={formData.year}
                    onChange={(e) => setFormData({ ...formData, year: parseInt(e.target.value) })}
                    className="input-f1 w-full px-4 py-2 rounded-lg"
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-300 mb-2">
                    Rainfall: {formData.rainfall}mm
                  </label>
                  <input
                    type="range"
                    min="0"
                    max="10"
                    step="0.1"
                    value={formData.rainfall}
                    onChange={(e) => setFormData({ ...formData, rainfall: parseFloat(e.target.value) })}
                    className="w-full"
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-300 mb-2">
                    Humidity: {formData.humidity}%
                  </label>
                  <input
                    type="range"
                    min="30"
                    max="100"
                    value={formData.humidity}
                    onChange={(e) => setFormData({ ...formData, humidity: parseInt(e.target.value) })}
                    className="w-full"
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-300 mb-2">
                    Air Temperature: {formData.air_temperature}°C
                  </label>
                  <input
                    type="range"
                    min="15"
                    max="40"
                    value={formData.air_temperature}
                    onChange={(e) => setFormData({ ...formData, air_temperature: parseInt(e.target.value) })}
                    className="w-full"
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-300 mb-2">
                    Track Temperature: {formData.track_temperature}°C
                  </label>
                  <input
                    type="range"
                    min="20"
                    max="50"
                    value={formData.track_temperature}
                    onChange={(e) => setFormData({ ...formData, track_temperature: parseInt(e.target.value) })}
                    className="w-full"
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-300 mb-2">
                    Pressure: {formData.pressure}mbar
                  </label>
                  <input
                    type="range"
                    min="980"
                    max="1040"
                    value={formData.pressure}
                    onChange={(e) => setFormData({ ...formData, pressure: parseInt(e.target.value) })}
                    className="w-full"
                  />
                </div>

                <button
                  onClick={handleAssess}
                  disabled={loading}
                  className="w-full px-6 py-3 bg-gradient-to-r from-f1-red to-f1-orange text-white font-bold rounded-lg btn-f1 glow-red hover:scale-105 transition-transform disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  {loading ? 'Assessing...' : 'Assess Risks'}
                </button>
              </div>
            </div>
          </div>

          {/* Results */}
          <div className="lg:col-span-2 space-y-6">
            {risks && (
              <motion.div
                initial={{ opacity: 0, scale: 0.95 }}
                animate={{ opacity: 1, scale: 1 }}
                className="space-y-6"
              >
                <div className="card-f1 bg-f1-gray/50 p-6 rounded-xl">
                  <h2 className="text-2xl font-bold text-white mb-6">Risk Assessment</h2>
                  
                  <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
                    <div className="bg-f1-black/50 p-4 rounded-lg border border-f1-red/30">
                      <Shield className="w-8 h-8 text-f1-red mb-2" />
                      <div className="text-gray-400 text-sm mb-1">Safety Car</div>
                      <div className="text-2xl font-bold text-f1-red">{(risks.safety_car * 100).toFixed(1)}%</div>
                      <div className={`text-xs mt-1 ${getRiskLevel(risks.safety_car).color}`}>
                        {getRiskLevel(risks.safety_car).level}
                      </div>
                    </div>

                    <div className="bg-f1-black/50 p-4 rounded-lg border border-f1-orange/30">
                      <AlertTriangle className="w-8 h-8 text-f1-orange mb-2" />
                      <div className="text-gray-400 text-sm mb-1">DNF Risk</div>
                      <div className="text-2xl font-bold text-f1-orange">{(risks.dnf * 100).toFixed(1)}%</div>
                      <div className={`text-xs mt-1 ${getRiskLevel(risks.dnf).color}`}>
                        {getRiskLevel(risks.dnf).level}
                      </div>
                    </div>

                    <div className="bg-f1-black/50 p-4 rounded-lg border border-f1-blue/30">
                      <Droplets className="w-8 h-8 text-f1-blue mb-2" />
                      <div className="text-gray-400 text-sm mb-1">Rain Risk</div>
                      <div className="text-2xl font-bold text-f1-blue">{(risks.rain_risk * 100).toFixed(1)}%</div>
                      <div className={`text-xs mt-1 ${getRiskLevel(risks.rain_risk).color}`}>
                        {getRiskLevel(risks.rain_risk).level}
                      </div>
                    </div>

                    <div className="bg-f1-black/50 p-4 rounded-lg border border-f1-yellow/30">
                      <Wrench className="w-8 h-8 text-f1-yellow mb-2" />
                      <div className="text-gray-400 text-sm mb-1">Mechanical</div>
                      <div className="text-2xl font-bold text-f1-yellow">{(risks.mechanical_failure * 100).toFixed(1)}%</div>
                      <div className={`text-xs mt-1 ${getRiskLevel(risks.mechanical_failure).color}`}>
                        {getRiskLevel(risks.mechanical_failure).level}
                      </div>
                    </div>
                  </div>

                  <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    <div>
                      <h3 className="text-xl font-bold text-white mb-4 flex items-center">
                        <TrendingUp className="w-5 h-5 mr-2 text-f1-red" />
                        Risk Comparison
                      </h3>
                      <ResponsiveContainer width="100%" height={300}>
                        <BarChart data={riskData}>
                          <CartesianGrid strokeDasharray="3 3" stroke="#2A2A3E" />
                          <XAxis dataKey="name" stroke="#FFFFFF" />
                          <YAxis stroke="#FFFFFF" tickFormatter={(value) => `${(value * 100).toFixed(0)}%`} />
                          <Tooltip
                            contentStyle={{ backgroundColor: '#1F1F2E', border: '1px solid #E10600' }}
                            labelStyle={{ color: '#FFFFFF' }}
                            formatter={(value) => `${(value * 100).toFixed(1)}%`}
                          />
                          <Bar dataKey="value" fill="#E10600" />
                        </BarChart>
                      </ResponsiveContainer>
                    </div>

                    <div>
                      <h3 className="text-xl font-bold text-white mb-4">Risk Distribution</h3>
                      <ResponsiveContainer width="100%" height={300}>
                        <PieChart>
                          <Pie
                            data={riskData}
                            cx="50%"
                            cy="50%"
                            labelLine={false}
                            label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
                            outerRadius={80}
                            fill="#8884d8"
                            dataKey="value"
                          >
                            {riskData.map((entry, index) => (
                              <Cell key={`cell-${index}`} fill={entry.color} />
                            ))}
                          </Pie>
                          <Tooltip
                            contentStyle={{ backgroundColor: '#1F1F2E', border: '1px solid #E10600' }}
                            formatter={(value) => `${(value * 100).toFixed(1)}%`}
                          />
                        </PieChart>
                      </ResponsiveContainer>
                    </div>
                  </div>
                </div>
              </motion.div>
            )}

            {!risks && (
              <div className="card-f1 bg-f1-gray/50 p-12 rounded-xl text-center">
                <AlertTriangle className="w-16 h-16 text-gray-500 mx-auto mb-4" />
                <p className="text-gray-400">Enter parameters and click "Assess Risks" to see results</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

export default RiskDetection

