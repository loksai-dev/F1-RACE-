import React from 'react'
import { motion } from 'framer-motion'

const F1Brands = () => {
  const brands = [
    { name: 'F1', color: '#E10600', x: 10, y: 15 },
    { name: 'Pirelli', color: '#FFD700', x: 85, y: 20 },
    { name: 'DHL', color: '#FF6600', x: 15, y: 80 },
    { name: 'Rolex', color: '#FFD700', x: 80, y: 75 },
  ]

  return (
    <div className="absolute inset-0 pointer-events-none overflow-hidden">
      {brands.map((brand, index) => (
        <motion.div
          key={brand.name}
          className="absolute"
          style={{
            left: `${brand.x}%`,
            top: `${brand.y}%`,
          }}
          initial={{ opacity: 0, scale: 0.8 }}
          animate={{
            opacity: [0.1, 0.15, 0.1],
            scale: [0.8, 1, 0.8],
            rotate: [0, 5, -5, 0]
          }}
          transition={{
            duration: 4 + index,
            repeat: Infinity,
            ease: 'easeInOut'
          }}
        >
          <div 
            className="text-4xl md:text-6xl font-black"
            style={{ color: brand.color, textShadow: `0 0 20px ${brand.color}40` }}
          >
            {brand.name}
          </div>
        </motion.div>
      ))}
    </div>
  )
}

export default F1Brands

