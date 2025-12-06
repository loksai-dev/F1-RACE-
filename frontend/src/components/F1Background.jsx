import React from 'react'
import { motion } from 'framer-motion'
import AnimatedF1Car from './AnimatedF1Car'
import F1Brands from './F1Brands'
import RaceTrack from './RaceTrack'

const F1Background = () => {
  return (
    <div className="fixed inset-0 overflow-hidden pointer-events-none z-0">
      {/* Animated F1 Cars */}
      <AnimatedF1Car 
        position={{ x: -10, y: 20 }} 
        speed={25}
        direction="right"
        size="large"
        opacity={0.08}
      />
      <AnimatedF1Car 
        position={{ x: -10, y: 50 }} 
        speed={30}
        direction="right"
        size="medium"
        opacity={0.06}
      />
      <AnimatedF1Car 
        position={{ x: -10, y: 75 }} 
        speed={35}
        direction="right"
        size="small"
        opacity={0.05}
      />
      
      {/* Reverse direction cars */}
      <AnimatedF1Car 
        position={{ x: 110, y: 30 }} 
        speed={28}
        direction="left"
        size="medium"
        opacity={0.07}
      />
      <AnimatedF1Car 
        position={{ x: 110, y: 65 }} 
        speed={32}
        direction="left"
        size="small"
        opacity={0.05}
      />

      {/* Floating F1 Logos */}
      <F1Brands />

      {/* Animated Checkered Pattern */}
      <motion.div
        className="absolute bottom-0 left-0 right-0 h-32 opacity-5"
        style={{
          backgroundImage: `
            repeating-linear-gradient(
              90deg,
              #FFFFFF 0px,
              #FFFFFF 20px,
              #000000 20px,
              #000000 40px
            )
          `
        }}
        animate={{
          x: [0, 40, 0]
        }}
        transition={{
          duration: 3,
          repeat: Infinity,
          ease: 'linear'
        }}
      />

      {/* Animated Speed Lines */}
      {[...Array(20)].map((_, i) => (
        <motion.div
          key={i}
          className="absolute"
          style={{
            left: `${(i * 5)}%`,
            top: `${20 + (i % 3) * 25}%`,
            width: '2px',
            height: '40px',
            background: 'linear-gradient(to bottom, transparent, #FFD700, transparent)',
            opacity: 0.1
          }}
          animate={{
            y: [0, -100, 0],
            opacity: [0.1, 0.3, 0.1]
          }}
          transition={{
            duration: 2 + (i % 3),
            repeat: Infinity,
            delay: i * 0.1,
            ease: 'linear'
          }}
        />
      ))}

      {/* Rotating F1 Logo Circles */}
      {[...Array(3)].map((_, i) => (
        <motion.div
          key={`circle-${i}`}
          className="absolute rounded-full border-2"
          style={{
            left: `${20 + i * 30}%`,
            top: `${30 + i * 20}%`,
            width: `${100 + i * 50}px`,
            height: `${100 + i * 50}px`,
            borderColor: '#E10600',
            opacity: 0.05
          }}
          animate={{
            rotate: 360,
            scale: [1, 1.2, 1]
          }}
          transition={{
            rotate: {
              duration: 20 + i * 5,
              repeat: Infinity,
              ease: 'linear'
            },
            scale: {
              duration: 4 + i,
              repeat: Infinity,
              ease: 'easeInOut'
            }
          }}
        />
      ))}

      {/* Pulsing Grid Points */}
      {[...Array(50)].map((_, i) => {
        const x = (i % 10) * 10
        const y = Math.floor(i / 10) * 10
        return (
          <motion.div
            key={`point-${i}`}
            className="absolute w-1 h-1 rounded-full bg-f1-red"
            style={{
              left: `${x}%`,
              top: `${y}%`,
            }}
            animate={{
              opacity: [0.1, 0.5, 0.1],
              scale: [1, 2, 1]
            }}
            transition={{
              duration: 2 + (i % 3),
              repeat: Infinity,
              delay: i * 0.05,
              ease: 'easeInOut'
            }}
          />
        )
      })}

      {/* Race Track at Bottom */}
      <RaceTrack />
    </div>
  )
}

export default F1Background

