import React from 'react'
import { motion } from 'framer-motion'

const AnimatedF1Car = ({ 
  position = { x: 0, y: 0 }, 
  speed = 20,
  direction = 'right',
  size = 'medium',
  opacity = 0.1 
}) => {
  const sizeMap = {
    small: { width: 120, height: 60 },
    medium: { width: 180, height: 90 },
    large: { width: 240, height: 120 }
  }

  const { width, height } = sizeMap[size]

  const carVariants = {
    animate: {
      x: direction === 'right' ? ['0vw', '100vw'] : ['100vw', '0vw'],
      transition: {
        x: {
          repeat: Infinity,
          duration: speed,
          ease: 'linear'
        }
      }
    }
  }

  return (
    <motion.div
      className="absolute pointer-events-none"
      style={{
        left: `${position.x}%`,
        top: `${position.y}%`,
        opacity: opacity
      }}
      variants={carVariants}
      animate="animate"
    >
      <svg 
        width={width} 
        height={height} 
        viewBox="0 0 200 100" 
        fill="none" 
        xmlns="http://www.w3.org/2000/svg"
      >
        {/* Front Wing */}
        <path d="M20 60 L30 50 L50 50 L60 60 Z" fill="#E10600" stroke="#FFD700" strokeWidth="2"/>
        <path d="M25 58 L30 52 L50 52 L55 58 Z" fill="#FF6600" opacity="0.6"/>
        
        {/* Nose */}
        <path d="M60 60 L70 45 L75 45 L80 60 Z" fill="#FFD700"/>
        <path d="M65 58 L70 48 L75 48 L78 58 Z" fill="#FF6600" opacity="0.7"/>
        
        {/* Cockpit */}
        <path d="M80 60 L85 50 L95 50 L100 60 Z" fill="#E10600"/>
        <rect x="85" y="52" width="8" height="6" fill="#000000" opacity="0.8"/>
        
        {/* Engine Cover */}
        <path d="M100 60 L110 55 L140 55 L150 60 Z" fill="#15151E"/>
        <path d="M105 58 L115 56 L135 56 L145 58 Z" fill="#E10600" opacity="0.5"/>
        
        {/* Rear Wing */}
        <path d="M150 60 L160 50 L175 50 L180 60 Z" fill="#E10600" stroke="#FFD700" strokeWidth="2"/>
        <path d="M155 58 L162 52 L173 52 L178 58 Z" fill="#FF6600" opacity="0.6"/>
        
        {/* Wheels */}
        <circle cx="70" cy="70" r="8" fill="#2A2A3E" stroke="#FFD700" strokeWidth="2"/>
        <circle cx="70" cy="70" r="5" fill="#E10600"/>
        <circle cx="70" cy="70" r="2" fill="#FFD700"/>
        
        <circle cx="160" cy="70" r="8" fill="#2A2A3E" stroke="#FFD700" strokeWidth="2"/>
        <circle cx="160" cy="70" r="5" fill="#E10600"/>
        <circle cx="160" cy="70" r="2" fill="#FFD700"/>
        
        {/* Number */}
        <text x="90" y="58" fill="#FFD700" fontSize="12" fontWeight="bold">F1</text>
        
        {/* Speed Lines */}
        <line x1="10" y1="50" x2="15" y2="50" stroke="#FFD700" strokeWidth="1" opacity="0.5"/>
        <line x1="10" y1="55" x2="12" y2="55" stroke="#FFD700" strokeWidth="1" opacity="0.5"/>
        <line x1="10" y1="60" x2="15" y2="60" stroke="#FFD700" strokeWidth="1" opacity="0.5"/>
      </svg>
    </motion.div>
  )
}

export default AnimatedF1Car

