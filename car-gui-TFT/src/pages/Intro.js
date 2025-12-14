import React, { useRef, useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

function Intro({ onFinish }) {
  const videoRef = useRef(null);
  const [videoLoaded, setVideoLoaded] = useState(false);
  const [exiting, setExiting] = useState(false);

  const handleVideoEnded = () => {
    setExiting(true);
    setTimeout(() => {
      onFinish();
    }, 700); // match transition duration
  };

  const handleCanPlay = () => {
    setVideoLoaded(true);
    videoRef.current.play().catch(() => {});
  };

  return (
    <AnimatePresence>
      {!exiting && (
        <motion.div
          key="intro"
          initial={{ opacity: 1 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0, scale: 0.98 }}
          transition={{ duration: 0.7, ease: [0.41, 1.2, 0.55, 1] }}
          style={{
            background: '#111',
            width: '100vw',
            height: '100vh',
            position: 'fixed',
            top: 0, left: 0,
            display: 'flex',
            justifyContent: 'center',
            alignItems: 'center',
            zIndex: 9999
          }}
        >
          {!videoLoaded && (
            <div style={{
              color: '#43b5d5',
              fontSize: 30,
              position: 'absolute'
            }}>
              Loading...
            </div>
          )}
          <video
            ref={videoRef}
            src="/intro.mp4"
            autoPlay
            onCanPlayThrough={handleCanPlay}
            onEnded={handleVideoEnded}
            style={{
              width: '100vw',
              height: '100vh',
              objectFit: 'cover',
              display: videoLoaded ? 'block' : 'none'
            }}
            playsInline
            muted
          />
        </motion.div>
      )}
    </AnimatePresence>
  );
}

export default Intro;