import React, { useState, useEffect } from 'react'
import { Gauge, TrendingDown, AlertCircle } from 'lucide-react'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts'
import axios from 'axios'
import { motion } from 'framer-motion'

const TyreDegradation = () => {
  const [drivers, setDrivers] = useState([])
  const [tracks, setTracks] = useState([])
  const [loading, setLoading] = useState(false)
  const [degradation, setDegradation] = useState(null)

  const [formData, setFormData] = useState({
    compound: 'SOFT',
    stint_length: 20,
    track_temperature: 35,
    driver_name: '',
    track_name: ''
  })

  useEffect(() => {
    fetchDrivers()
    fetchTracks()
  }, [])

  const fetchDrivers = async () => {
    try {
      const response = await axios.get('/api/drivers')
      setDrivers(response.data)
    } catch (error) {
      console.error('Error fetching drivers:', error)
    }
  }

  const fetchTracks = async () => {
    try {
      const response = await axios.get('/api/tracks')
      setTracks(response.data)
    } catch (error) {
      console.error('Error fetching tracks:', error)
    }
  }

  const handleAnalyze = async () => {
    setLoading(true)
    try {
      // Simulate degradation analysis (would call actual API endpoint)
      // For now, generate synthetic data based on compound
      const degradationRates = {
        'SOFT': 0.15,
        'MEDIUM': 0.10,
        'HARD': 0.08,
        'INTERMEDIATE': 0.20,
        'WET': 0.25
      }

      const baseTime = 90.0
      const degradationRate = degradationRates[formData.compound] || 0.12
      const laps = Array.from({ length: formData.stint_length }, (_, i) => i + 1)
      const predictedTimes = laps.map(lap => baseTime + degradationRate * (lap - 1))

      setDegradation({
        degradation_rate: degradationRate,
        laps: laps,
        predicted_times: predictedTimes,
        base_time: baseTime,
        total_degradation: predictedTimes[predictedTimes.length - 1] - predictedTimes[0]
      })
    } catch (error) {
      console.error('Error analyzing degradation:', error)
      alert('Error analyzing degradation. Please check if the API is running.')
    } finally {
      setLoading(false)
    }
  }

  const chartData = degradation ? degradation.laps.map((lap, i) => ({
    lap,
    time: degradation.predicted_times[i]
  })) : []

  return (
    <div className="min-h-screen py-8">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="mb-8"
        >
          <h1 className="text-4xl font-bold text-white mb-2 flex items-center">
            <Gauge className="w-10 h-10 mr-3 text-f1-red" />
            Tyre Degradation Analysis
          </h1>
          <p className="text-gray-400">Analyze and visualize tyre degradation curves</p>
        </motion.div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Input Form */}
          <div className="lg:col-span-1">
            <div className="card-f1 bg-f1-gray/50 p-6 rounded-xl">
              <h2 className="text-2xl font-bold text-white mb-6">Parameters</h2>
              
              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-300 mb-2">Tyre Compound</label>
                  <select
                    value={formData.compound}
                    onChange={(e) => setFormData({ ...formData, compound: e.target.value })}
                    className="input-f1 w-full px-4 py-2 rounded-lg"
                  >
                    <option value="SOFT">SOFT</option>
                    <option value="MEDIUM">MEDIUM</option>
                    <option value="HARD">HARD</option>
                    <option value="INTERMEDIATE">INTERMEDIATE</option>
                    <option value="WET">WET</option>
                  </select>
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-300 mb-2">
                    Stint Length: {formData.stint_length} laps
                  </label>
                  <input
                    type="range"
                    min="5"
                    max="50"
                    value={formData.stint_length}
                    onChange={(e) => setFormData({ ...formData, stint_length: parseInt(e.target.value) })}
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
                  <label className="block text-sm font-medium text-gray-300 mb-2">Driver (Optional)</label>
                  <select
                    value={formData.driver_name}
                    onChange={(e) => setFormData({ ...formData, driver_name: e.target.value })}
                    className="input-f1 w-full px-4 py-2 rounded-lg"
                  >
                    <option value="">None</option>
                    {drivers.map((driver) => (
                      <option key={driver.id} value={driver.name}>
                        {driver.name} ({driver.abbreviation})
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-300 mb-2">Track (Optional)</label>
                  <select
                    value={formData.track_name}
                    onChange={(e) => setFormData({ ...formData, track_name: e.target.value })}
                    className="input-f1 w-full px-4 py-2 rounded-lg"
                  >
                    <option value="">None</option>
                    {tracks.map((track) => (
                      <option key={track.id} value={track.name}>
                        {track.name}
                      </option>
                    ))}
                  </select>
                </div>

                <button
                  onClick={handleAnalyze}
                  disabled={loading}
                  className="w-full px-6 py-3 bg-gradient-to-r from-f1-red to-f1-orange text-white font-bold rounded-lg btn-f1 glow-red hover:scale-105 transition-transform disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  {loading ? 'Analyzing...' : 'Analyze Degradation'}
                </button>
              </div>
            </div>
          </div>

          {/* Results */}
          <div className="lg:col-span-2 space-y-6">
            {degradation && (
              <motion.div
                initial={{ opacity: 0, scale: 0.95 }}
                animate={{ opacity: 1, scale: 1 }}
                className="space-y-6"
              >
                <div className="card-f1 bg-f1-gray/50 p-6 rounded-xl">
                  <h2 className="text-2xl font-bold text-white mb-6">Degradation Analysis</h2>
                  
                  <div className="grid grid-cols-3 gap-4 mb-6">
                    <div className="bg-f1-black/50 p-4 rounded-lg border border-f1-red/30">
                      <div className="text-gray-400 text-sm mb-1">Degradation Rate</div>
                      <div className="text-3xl font-bold text-f1-red">{degradation.degradation_rate.toFixed(3)} s/lap</div>
                    </div>
                    <div className="bg-f1-black/50 p-4 rounded-lg border border-f1-orange/30">
                      <div className="text-gray-400 text-sm mb-1">Base Time</div>
                      <div className="text-3xl font-bold text-f1-orange">{degradation.base_time.toFixed(2)}s</div>
                    </div>
                    <div className="bg-f1-black/50 p-4 rounded-lg border border-f1-yellow/30">
                      <div className="text-gray-400 text-sm mb-1">Total Degradation</div>
                      <div className="text-3xl font-bold text-f1-yellow">{degradation.total_degradation.toFixed(2)}s</div>
                    </div>
                  </div>

                  <div className="mt-6">
                    <h3 className="text-xl font-bold text-white mb-4 flex items-center">
                      <TrendingDown className="w-5 h-5 mr-2 text-f1-red" />
                      Degradation Curve
                    </h3>
                    <ResponsiveContainer width="100%" height={400}>
                      <LineChart data={chartData}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#2A2A3E" />
                        <XAxis dataKey="lap" stroke="#FFFFFF" label={{ value: 'Lap Number', position: 'insideBottom', offset: -5, fill: '#FFFFFF' }} />
                        <YAxis stroke="#FFFFFF" label={{ value: 'Lap Time (s)', angle: -90, position: 'insideLeft', fill: '#FFFFFF' }} />
                        <Tooltip
                          contentStyle={{ backgroundColor: '#1F1F2E', border: '1px solid #E10600' }}
                          labelStyle={{ color: '#FFFFFF' }}
                        />
                        <Legend />
                        <Line
                          type="monotone"
                          dataKey="time"
                          stroke="#E10600"
                          strokeWidth={3}
                          name="Predicted Lap Time"
                          dot={{ fill: '#E10600', r: 4 }}
                          activeDot={{ r: 6 }}
                        />
                      </LineChart>
                    </ResponsiveContainer>
                  </div>
                </div>
              </motion.div>
            )}

            {!degradation && (
              <div className="card-f1 bg-f1-gray/50 p-12 rounded-xl text-center">
                <AlertCircle className="w-16 h-16 text-gray-500 mx-auto mb-4" />
                <p className="text-gray-400">Enter parameters and click "Analyze Degradation" to see results</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

export default TyreDegradation

