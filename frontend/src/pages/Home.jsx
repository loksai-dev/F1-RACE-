import React from 'react'
import { Link } from 'react-router-dom'
import { TrendingUp, Target, AlertTriangle, MessageSquare, BarChart3, Zap } from 'lucide-react'
import { motion } from 'framer-motion'

const Home = () => {
  const features = [
    {
      icon: <TrendingUp className="w-8 h-8" />,
      title: 'Race Time Prediction',
      description: 'Predict lap times with ML models based on tyre compound, driver, track, and weather conditions.',
      link: '/race-time',
      color: 'from-f1-red to-f1-orange'
    },
    {
      icon: <Target className="w-8 h-8" />,
      title: 'Tyre Degradation',
      description: 'Analyze and visualize tyre degradation curves for different compounds and conditions.',
      link: '/tyre-degradation',
      color: 'from-f1-orange to-f1-yellow'
    },
    {
      icon: <Zap className="w-8 h-8" />,
      title: 'Strategy Optimizer',
      description: 'Find optimal pit stop strategies with compound selection and timing recommendations.',
      link: '/strategy',
      color: 'from-f1-yellow to-f1-orange'
    },
    {
      icon: <AlertTriangle className="w-8 h-8" />,
      title: 'Risk Detection',
      description: 'Predict safety car probability, DNF risk, and weather-related race risks.',
      link: '/risks',
      color: 'from-f1-red to-f1-orange'
    },
    {
      icon: <MessageSquare className="w-8 h-8" />,
      title: 'AI Chatbot',
      description: 'Ask natural language questions about F1 strategy and get intelligent recommendations.',
      link: '/chatbot',
      color: 'from-f1-blue to-f1-red'
    },
    {
      icon: <BarChart3 className="w-8 h-8" />,
      title: 'Data Explorer',
      description: 'Browse historical race data, telemetry, and performance metrics.',
      link: '/data',
      color: 'from-f1-gray to-f1-light-gray'
    },
  ]

  return (
    <div className="min-h-screen">
      {/* Hero Section */}
      <section className="relative overflow-hidden">
        <div className="absolute inset-0 bg-gradient-to-br from-f1-red/20 via-transparent to-f1-orange/20"></div>
        {/* Additional animated elements */}
        <div className="absolute inset-0">
          {/* Floating F1 Number Badges */}
          {[33, 1, 44, 11, 16].map((num, i) => (
            <motion.div
              key={num}
              className="absolute"
              style={{
                left: `${15 + i * 15}%`,
                top: `${20 + (i % 2) * 60}%`,
              }}
              animate={{
                y: [0, -20, 0],
                rotate: [0, 5, -5, 0],
                opacity: [0.1, 0.2, 0.1]
              }}
              transition={{
                duration: 3 + i,
                repeat: Infinity,
                ease: 'easeInOut'
              }}
            >
              <div className="w-16 h-16 rounded-full border-2 border-f1-red flex items-center justify-center bg-f1-black/50">
                <span className="text-f1-red font-black text-xl">{num}</span>
              </div>
            </motion.div>
          ))}
        </div>
        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-20 z-10">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
            className="text-center"
          >
            <h1 className="text-5xl md:text-7xl font-black mb-6">
              <span className="gradient-text">F1 Race Performance</span>
              <br />
              <span className="text-white">Strategy AI Analyzer</span>
            </h1>
            <p className="text-xl md:text-2xl text-gray-300 mb-8 max-w-3xl mx-auto">
              Advanced AI-powered system for predicting race performance, optimizing pit strategies, 
              and providing real-time strategy recommendations using machine learning.
            </p>
            <div className="flex flex-wrap justify-center gap-4">
              <Link
                to="/strategy"
                className="px-8 py-4 bg-gradient-to-r from-f1-red to-f1-orange text-white font-bold rounded-lg btn-f1 glow-red hover:scale-105 transition-transform"
              >
                Optimize Strategy
              </Link>
              <Link
                to="/chatbot"
                className="px-8 py-4 bg-f1-gray text-white font-bold rounded-lg btn-f1 border border-f1-red/50 hover:bg-f1-light-gray transition-colors"
              >
                Ask AI Chatbot
              </Link>
            </div>
          </motion.div>
        </div>
      </section>

      {/* Features Grid */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
        <motion.div
          initial={{ opacity: 0 }}
          whileInView={{ opacity: 1 }}
          viewport={{ once: true }}
          className="text-center mb-12"
        >
          <h2 className="text-4xl font-bold text-white mb-4">Features</h2>
          <p className="text-gray-400 text-lg">Comprehensive F1 analytics and strategy tools</p>
        </motion.div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {features.map((feature, index) => (
            <motion.div
              key={index}
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ delay: index * 0.1 }}
            >
              <Link to={feature.link}>
                <div className="card-f1 bg-f1-gray/50 p-6 rounded-xl h-full hover:bg-f1-gray/70 transition-all">
                  <div className={`w-16 h-16 bg-gradient-to-br ${feature.color} rounded-lg flex items-center justify-center text-white mb-4`}>
                    {feature.icon}
                  </div>
                  <h3 className="text-xl font-bold text-white mb-2">{feature.title}</h3>
                  <p className="text-gray-400">{feature.description}</p>
                </div>
              </Link>
            </motion.div>
          ))}
        </div>
      </section>

      {/* Stats Section */}
      <section className="bg-f1-black/50 py-16">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid grid-cols-2 md:grid-cols-4 gap-8">
            {[
              { label: 'ML Models', value: '4' },
              { label: 'Data Sources', value: '2+' },
              { label: 'Accuracy', value: '95%+' },
              { label: 'Features', value: '10+' },
            ].map((stat, index) => (
              <motion.div
                key={index}
                initial={{ opacity: 0, scale: 0.8 }}
                whileInView={{ opacity: 1, scale: 1 }}
                viewport={{ once: true }}
                transition={{ delay: index * 0.1 }}
                className="text-center"
              >
                <div className="text-4xl font-black gradient-text mb-2">{stat.value}</div>
                <div className="text-gray-400">{stat.label}</div>
              </motion.div>
            ))}
          </div>
        </div>
      </section>
    </div>
  )
}

export default Home

