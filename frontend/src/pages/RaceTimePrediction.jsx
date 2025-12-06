import React, { useState, useEffect } from 'react'
import { Clock, TrendingUp, AlertCircle } from 'lucide-react'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts'
import axios from 'axios'
import { motion } from 'framer-motion'

const RaceTimePrediction = () => {
  const [drivers, setDrivers] = useState([])
  const [tracks, setTracks] = useState([])
  const [loading, setLoading] = useState(false)
  const [prediction, setPrediction] = useState(null)
  const [stintPredictions, setStintPredictions] = useState([])

  const [formData, setFormData] = useState({
    driver_name: 'VER',
    track_name: 'Monaco',
    compound: 'SOFT',
    lap_number: 10,
    stint_length: 20,
    air_temperature: 25,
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

  const handlePredict = async () => {
    setLoading(true)
    try {
      const response = await axios.post('/api/predict/lap-time', formData)
      setPrediction(response.data)

      // Generate predictions for entire stint
      const predictions = []
      for (let lap = 1; lap <= formData.stint_length; lap++) {
        const lapResponse = await axios.post('/api/predict/lap-time', {
          ...formData,
          lap_number: lap
        })
        predictions.push({
          lap,
          time: lapResponse.data.predicted_lap_time,
          lower: lapResponse.data.confidence_interval_lower,
          upper: lapResponse.data.confidence_interval_upper
        })
      }
      setStintPredictions(predictions)
    } catch (error) {
      console.error('Error predicting:', error)
      alert('Error making prediction. Please check if the API is running.')
    } finally {
      setLoading(false)
    }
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
            <Clock className="w-10 h-10 mr-3 text-f1-red" />
            Race Time Prediction
          </h1>
          <p className="text-gray-400">Predict lap times based on various race conditions</p>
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
                    Lap Number: {formData.lap_number}
                  </label>
                  <input
                    type="range"
                    min="1"
                    max="70"
                    value={formData.lap_number}
                    onChange={(e) => setFormData({ ...formData, lap_number: parseInt(e.target.value) })}
                    className="w-full"
                  />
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
                  onClick={handlePredict}
                  disabled={loading}
                  className="w-full px-6 py-3 bg-gradient-to-r from-f1-red to-f1-orange text-white font-bold rounded-lg btn-f1 glow-red hover:scale-105 transition-transform disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  {loading ? 'Predicting...' : 'Predict Lap Time'}
                </button>
              </div>
            </div>
          </div>

          {/* Results */}
          <div className="lg:col-span-2 space-y-6">
            {prediction && (
              <motion.div
                initial={{ opacity: 0, scale: 0.95 }}
                animate={{ opacity: 1, scale: 1 }}
                className="card-f1 bg-f1-gray/50 p-6 rounded-xl"
              >
                <h2 className="text-2xl font-bold text-white mb-6">Prediction Results</h2>
                
                <div className="grid grid-cols-3 gap-4 mb-6">
                  <div className="bg-f1-black/50 p-4 rounded-lg border border-f1-red/30">
                    <div className="text-gray-400 text-sm mb-1">Predicted Time</div>
                    <div className="text-3xl font-bold text-f1-red">{prediction.predicted_lap_time.toFixed(2)}s</div>
                  </div>
                  <div className="bg-f1-black/50 p-4 rounded-lg border border-f1-orange/30">
                    <div className="text-gray-400 text-sm mb-1">Confidence</div>
                    <div className="text-3xl font-bold text-f1-orange">{(prediction.confidence * 100).toFixed(0)}%</div>
                  </div>
                  <div className="bg-f1-black/50 p-4 rounded-lg border border-f1-yellow/30">
                    <div className="text-gray-400 text-sm mb-1">Range</div>
                    <div className="text-lg font-bold text-f1-yellow">
                      {prediction.confidence_interval_lower.toFixed(2)}s - {prediction.confidence_interval_upper.toFixed(2)}s
                    </div>
                  </div>
                </div>

                {stintPredictions.length > 0 && (
                  <div className="mt-6">
                    <h3 className="text-xl font-bold text-white mb-4 flex items-center">
                      <TrendingUp className="w-5 h-5 mr-2 text-f1-red" />
                      Stint Performance
                    </h3>
                    <ResponsiveContainer width="100%" height={300}>
                      <LineChart data={stintPredictions}>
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
                          name="Predicted Time"
                          dot={{ fill: '#E10600', r: 3 }}
                        />
                        <Line
                          type="monotone"
                          dataKey="lower"
                          stroke="#FF6600"
                          strokeWidth={1}
                          strokeDasharray="5 5"
                          name="Lower Bound"
                        />
                        <Line
                          type="monotone"
                          dataKey="upper"
                          stroke="#FF6600"
                          strokeWidth={1}
                          strokeDasharray="5 5"
                          name="Upper Bound"
                        />
                      </LineChart>
                    </ResponsiveContainer>
                  </div>
                )}
              </motion.div>
            )}

            {!prediction && (
              <div className="card-f1 bg-f1-gray/50 p-12 rounded-xl text-center">
                <AlertCircle className="w-16 h-16 text-gray-500 mx-auto mb-4" />
                <p className="text-gray-400">Enter parameters and click "Predict Lap Time" to see results</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

export default RaceTimePrediction

