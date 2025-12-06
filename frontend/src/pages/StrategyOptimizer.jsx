import React, { useState, useEffect } from 'react'
import { Target, Flag, TrendingUp, AlertCircle } from 'lucide-react'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, BarChart, Bar } from 'recharts'
import axios from 'axios'
import { motion } from 'framer-motion'

const StrategyOptimizer = () => {
  const [drivers, setDrivers] = useState([])
  const [tracks, setTracks] = useState([])
  const [loading, setLoading] = useState(false)
  const [strategy, setStrategy] = useState(null)
  const [simulation, setSimulation] = useState(null)

  const [formData, setFormData] = useState({
    driver_name: 'VER',
    track_name: 'Monaco',
    total_laps: 58,
    available_compounds: ['SOFT', 'MEDIUM', 'HARD'],
    track_temperature: 35,
    rainfall: 0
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

  const handleOptimize = async () => {
    setLoading(true)
    try {
      const response = await axios.post('/api/optimize/strategy', formData)
      setStrategy(response.data)

      // Generate simulation data
      if (response.data) {
        const simData = []
        let currentLap = 1
        let compoundIndex = 0

        response.data.stint_lengths.forEach((length, idx) => {
          for (let i = 0; i < length; i++) {
            const baseTime = 90 + (idx * 2) // Simulate degradation
            const lapTime = baseTime + (i * 0.1) // Degradation per lap
            simData.push({
              lap: currentLap,
              time: lapTime,
              compound: response.data.compounds[compoundIndex]
            })
            currentLap++
          }
          compoundIndex++
        })

        setSimulation(simData)
      }
    } catch (error) {
      console.error('Error optimizing strategy:', error)
      alert('Error optimizing strategy. Please check if the API is running.')
    } finally {
      setLoading(false)
    }
  }

  const compoundColors = {
    'SOFT': '#E10600',
    'MEDIUM': '#FFD700',
    'HARD': '#FFFFFF',
    'INTERMEDIATE': '#00FF00',
    'WET': '#0066CC'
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
            <Target className="w-10 h-10 mr-3 text-f1-red" />
            Pit Strategy Optimizer
          </h1>
          <p className="text-gray-400">Find optimal pit stop strategies with compound selection</p>
        </motion.div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Input Form */}
          <div className="lg:col-span-1">
            <div className="card-f1 bg-f1-gray/50 p-6 rounded-xl">
              <h2 className="text-2xl font-bold text-white mb-6">Parameters</h2>
              
              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-300 mb-2">Driver</label>
                  <select
                    value={formData.driver_name}
                    onChange={(e) => setFormData({ ...formData, driver_name: e.target.value })}
                    className="input-f1 w-full px-4 py-2 rounded-lg"
                  >
                    {drivers.map((driver) => (
                      <option key={driver.id} value={driver.name}>
                        {driver.name} ({driver.abbreviation})
                      </option>
                    ))}
                  </select>
                </div>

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
                  <label className="block text-sm font-medium text-gray-300 mb-2">
                    Total Laps: {formData.total_laps}
                  </label>
                  <input
                    type="range"
                    min="30"
                    max="80"
                    value={formData.total_laps}
                    onChange={(e) => setFormData({ ...formData, total_laps: parseInt(e.target.value) })}
                    className="w-full"
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-300 mb-2">Available Compounds</label>
                  {['SOFT', 'MEDIUM', 'HARD', 'INTERMEDIATE', 'WET'].map((compound) => (
                    <label key={compound} className="flex items-center space-x-2 mb-2">
                      <input
                        type="checkbox"
                        checked={formData.available_compounds.includes(compound)}
                        onChange={(e) => {
                          if (e.target.checked) {
                            setFormData({
                              ...formData,
                              available_compounds: [...formData.available_compounds, compound]
                            })
                          } else {
                            setFormData({
                              ...formData,
                              available_compounds: formData.available_compounds.filter(c => c !== compound)
                            })
                          }
                        }}
                        className="rounded"
                      />
                      <span className="text-gray-300">{compound}</span>
                    </label>
                  ))}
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

                <button
                  onClick={handleOptimize}
                  disabled={loading || formData.available_compounds.length === 0}
                  className="w-full px-6 py-3 bg-gradient-to-r from-f1-red to-f1-orange text-white font-bold rounded-lg btn-f1 glow-red hover:scale-105 transition-transform disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  {loading ? 'Optimizing...' : 'Optimize Strategy'}
                </button>
              </div>
            </div>
          </div>

          {/* Results */}
          <div className="lg:col-span-2 space-y-6">
            {strategy && (
              <motion.div
                initial={{ opacity: 0, scale: 0.95 }}
                animate={{ opacity: 1, scale: 1 }}
                className="space-y-6"
              >
                <div className="card-f1 bg-f1-gray/50 p-6 rounded-xl">
                  <h2 className="text-2xl font-bold text-white mb-6">Optimal Strategy</h2>
                  
                  <div className="grid grid-cols-3 gap-4 mb-6">
                    <div className="bg-f1-black/50 p-4 rounded-lg border border-f1-red/30">
                      <div className="text-gray-400 text-sm mb-1">Number of Stops</div>
                      <div className="text-3xl font-bold text-f1-red">{strategy.num_stops}</div>
                    </div>
                    <div className="bg-f1-black/50 p-4 rounded-lg border border-f1-orange/30">
                      <div className="text-gray-400 text-sm mb-1">Estimated Time</div>
                      <div className="text-2xl font-bold text-f1-orange">{strategy.estimated_total_time.toFixed(1)}s</div>
                    </div>
                    <div className="bg-f1-black/50 p-4 rounded-lg border border-f1-yellow/30">
                      <div className="text-gray-400 text-sm mb-1">Confidence</div>
                      <div className="text-3xl font-bold text-f1-yellow">{(strategy.confidence * 100).toFixed(0)}%</div>
                    </div>
                  </div>

                  <div className="space-y-4 mb-6">
                    <div>
                      <div className="text-gray-400 text-sm mb-2">Pit Laps</div>
                      <div className="flex flex-wrap gap-2">
                        {strategy.pit_laps.map((lap, idx) => (
                          <span key={idx} className="px-4 py-2 bg-f1-red/20 text-f1-red rounded-lg font-bold border border-f1-red/50">
                            Lap {lap}
                          </span>
                        ))}
                      </div>
                    </div>

                    <div>
                      <div className="text-gray-400 text-sm mb-2">Compound Sequence</div>
                      <div className="flex items-center space-x-2">
                        {strategy.compounds.map((compound, idx) => (
                          <React.Fragment key={idx}>
                            <span
                              className="px-4 py-2 rounded-lg font-bold text-white"
                              style={{ backgroundColor: compoundColors[compound] || '#666' }}
                            >
                              {compound}
                            </span>
                            {idx < strategy.compounds.length - 1 && (
                              <span className="text-f1-red">→</span>
                            )}
                          </React.Fragment>
                        ))}
                      </div>
                    </div>

                    <div>
                      <div className="text-gray-400 text-sm mb-2">Stint Lengths</div>
                      <div className="flex flex-wrap gap-2">
                        {strategy.stint_lengths.map((length, idx) => (
                          <span key={idx} className="px-4 py-2 bg-f1-gray text-white rounded-lg font-medium">
                            Stint {idx + 1}: {length} laps
                          </span>
                        ))}
                      </div>
                    </div>
                  </div>

                  {simulation && simulation.length > 0 && (
                    <div className="mt-6">
                      <h3 className="text-xl font-bold text-white mb-4 flex items-center">
                        <Flag className="w-5 h-5 mr-2 text-f1-red" />
                        Strategy Simulation
                      </h3>
                      <ResponsiveContainer width="100%" height={400}>
                        <LineChart data={simulation}>
                          <CartesianGrid strokeDasharray="3 3" stroke="#2A2A3E" />
                          <XAxis dataKey="lap" stroke="#FFFFFF" />
                          <YAxis stroke="#FFFFFF" />
                          <Tooltip
                            contentStyle={{ backgroundColor: '#1F1F2E', border: '1px solid #E10600' }}
                            labelStyle={{ color: '#FFFFFF' }}
                          />
                          <Legend />
                          <Line
                            type="monotone"
                            dataKey="time"
                            stroke="#E10600"
                            strokeWidth={2}
                            name="Lap Time"
                            dot={false}
                          />
                        </LineChart>
                      </ResponsiveContainer>
                    </div>
                  )}
                </div>
              </motion.div>
            )}

            {!strategy && (
              <div className="card-f1 bg-f1-gray/50 p-12 rounded-xl text-center">
                <AlertCircle className="w-16 h-16 text-gray-500 mx-auto mb-4" />
                <p className="text-gray-400">Enter parameters and click "Optimize Strategy" to see results</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

export default StrategyOptimizer

