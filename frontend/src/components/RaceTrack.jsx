import React from 'react'
import { motion } from 'framer-motion'

const RaceTrack = () => {
  return (
    <div className="absolute bottom-0 left-0 right-0 h-40 opacity-10 pointer-events-none">
      <svg 
        viewBox="0 0 1200 200" 
        className="w-full h-full"
        preserveAspectRatio="none"
      >
        {/* Track Path */}
        <motion.path
          d="M0,100 Q300,50 600,100 T1200,100"
          stroke="#FFD700"
          strokeWidth="4"
          fill="none"
          strokeDasharray="10,5"
          initial={{ pathLength: 0 }}
          animate={{ pathLength: 1 }}
          transition={{
            duration: 3,
            repeat: Infinity,
            ease: 'linear'
          }}
        />
        
        {/* Track Borders */}
        <motion.path
          d="M0,90 Q300,40 600,90 T1200,90"
          stroke="#E10600"
          strokeWidth="2"
          fill="none"
          opacity="0.5"
          initial={{ pathLength: 0 }}
          animate={{ pathLength: 1 }}
          transition={{
            duration: 3,
            repeat: Infinity,
            ease: 'linear',
            delay: 0.1
          }}
        />
        <motion.path
          d="M0,110 Q300,60 600,110 T1200,110"
          stroke="#E10600"
          strokeWidth="2"
          fill="none"
          opacity="0.5"
          initial={{ pathLength: 0 }}
          animate={{ pathLength: 1 }}
          transition={{
            duration: 3,
            repeat: Infinity,
            ease: 'linear',
            delay: 0.1
          }}
        />
        
        {/* Track Markings */}
        {[...Array(12)].map((_, i) => (
          <motion.line
            key={i}
            x1={i * 100}
            y1="95"
            x2={i * 100}
            y2="105"
            stroke="#FFD700"
            strokeWidth="2"
            opacity="0.6"
            initial={{ opacity: 0 }}
            animate={{ opacity: [0, 0.6, 0] }}
            transition={{
              duration: 1,
              repeat: Infinity,
              delay: i * 0.1
            }}
          />
        ))}
      </svg>
    </div>
  )
}

export default RaceTrack

