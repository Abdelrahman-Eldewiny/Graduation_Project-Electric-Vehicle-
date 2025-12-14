import React from 'react';
import { motion } from 'framer-motion';

const variants = {
  initial: direction => ({
    x: direction === 'left' ? 200 : -200,
    opacity: 0,
    position: 'absolute',
    width: '100%',
    zIndex: 0,
  }),
  animate: {
    x: 0,
    opacity: 1,
    position: 'relative',
    width: '100%',
    zIndex: 1,
    transition: { duration: 0.6, ease: [0.41, 1.2, 0.55, 1] },
  },
  exit: direction => ({
    x: direction === 'left' ? -200 : 200,
    opacity: 0,
    position: 'absolute',
    width: '100%',
    zIndex: 0,
    transition: { duration: 0.6, ease: [0.41, 1.2, 0.55, 1] },
  }),
};

export default function PageTransition({ children, direction }) {
  return (
    <motion.div
      custom={direction}
      variants={variants}
      initial="initial"
      animate="animate"
      exit="exit"
      style={{ minHeight: '100vh' }}
    >
      {children}
    </motion.div>
  );
}