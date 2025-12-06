import React, { useState, useEffect } from 'react'
import { Database, Search, Download } from 'lucide-react'
import axios from 'axios'
import { motion } from 'framer-motion'

const DataExplorer = () => {
  const [drivers, setDrivers] = useState([])
  const [tracks, setTracks] = useState([])
  const [races, setRaces] = useState([])
  const [loading, setLoading] = useState(false)
  const [activeTab, setActiveTab] = useState('drivers')

  useEffect(() => {
    fetchData()
  }, [])

  const fetchData = async () => {
    setLoading(true)
    try {
      const [driversRes, tracksRes] = await Promise.all([
        axios.get('/api/drivers'),
        axios.get('/api/tracks')
      ])
      setDrivers(driversRes.data)
      setTracks(tracksRes.data)
      // Races would need a separate endpoint
    } catch (error) {
      console.error('Error fetching data:', error)
    } finally {
      setLoading(false)
    }
  }

  const tabs = [
    { id: 'drivers', label: 'Drivers', icon: '👤' },
    { id: 'tracks', label: 'Tracks', icon: '🏁' },
    { id: 'races', label: 'Races', icon: '🏎️' },
  ]

  return (
    <div className="min-h-screen py-8">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="mb-8"
        >
          <h1 className="text-4xl font-bold text-white mb-2 flex items-center">
            <Database className="w-10 h-10 mr-3 text-f1-red" />
            Data Explorer
          </h1>
          <p className="text-gray-400">Browse historical race data, drivers, and tracks</p>
        </motion.div>

        {/* Tabs */}
        <div className="mb-6">
          <div className="flex space-x-2 border-b border-f1-gray/50">
            {tabs.map((tab) => (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`px-6 py-3 font-medium transition-colors ${
                  activeTab === tab.id
                    ? 'text-f1-red border-b-2 border-f1-red'
                    : 'text-gray-400 hover:text-white'
                }`}
              >
                <span className="mr-2">{tab.icon}</span>
                {tab.label}
              </button>
            ))}
          </div>
        </div>

        {/* Content */}
        <div className="card-f1 bg-f1-gray/50 rounded-xl p-6">
          {loading ? (
            <div className="text-center py-12">
              <div className="loading-spinner w-12 h-12 mx-auto mb-4"></div>
              <p className="text-gray-400">Loading data...</p>
            </div>
          ) : (
            <>
              {activeTab === 'drivers' && (
                <div>
                  <h2 className="text-2xl font-bold text-white mb-4">Drivers</h2>
                  <div className="overflow-x-auto">
                    <table className="w-full">
                      <thead>
                        <tr className="border-b border-f1-gray/50">
                          <th className="text-left py-3 px-4 text-gray-300">Name</th>
                          <th className="text-left py-3 px-4 text-gray-300">Abbreviation</th>
                          <th className="text-left py-3 px-4 text-gray-300">Team</th>
                          <th className="text-left py-3 px-4 text-gray-300">Number</th>
                        </tr>
                      </thead>
                      <tbody>
                        {drivers.map((driver) => (
                          <tr key={driver.id} className="border-b border-f1-gray/30 hover:bg-f1-black/30 transition-colors">
                            <td className="py-3 px-4 text-white">{driver.name}</td>
                            <td className="py-3 px-4 text-gray-300">{driver.abbreviation}</td>
                            <td className="py-3 px-4 text-gray-300">{driver.team || 'N/A'}</td>
                            <td className="py-3 px-4 text-gray-300">{driver.driver_number}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>
              )}

              {activeTab === 'tracks' && (
                <div>
                  <h2 className="text-2xl font-bold text-white mb-4">Tracks</h2>
                  <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                    {tracks.map((track) => (
                      <div key={track.id} className="bg-f1-black/50 p-4 rounded-lg border border-f1-gray/30 hover:border-f1-red/50 transition-colors">
                        <h3 className="text-lg font-bold text-white mb-2">{track.name}</h3>
                        <p className="text-gray-400 text-sm mb-1">Country: {track.country}</p>
                        <p className="text-gray-400 text-sm mb-1">Location: {track.location}</p>
                        <p className="text-gray-400 text-sm">Type: {track.track_type || 'N/A'}</p>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {activeTab === 'races' && (
                <div>
                  <h2 className="text-2xl font-bold text-white mb-4">Races</h2>
                  <div className="text-center py-12 text-gray-400">
                    <p>Race data will be displayed here once the API endpoint is available.</p>
                    <p className="text-sm mt-2">This feature requires additional backend implementation.</p>
                  </div>
                </div>
              )}
            </>
          )}
        </div>
      </div>
    </div>
  )
}

export default DataExplorer

