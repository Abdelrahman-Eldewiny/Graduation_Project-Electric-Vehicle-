import React, { useState, useRef } from 'react';
import { Routes, Route, Navigate, useLocation } from 'react-router-dom';
import { AnimatePresence } from 'framer-motion';
import './App.css';
import Intro from './pages/Intro';
import Home from './pages/Home';
import Monitoring from './pages/Monitoring';
import Parking from './pages/Parking';
import Music from './pages/Music';
import Navbar from './components/Navbar';
import PageTransition from './components/PageTransition';

const pageOrder = ['/', '/monitoring', '/parking', '/music'];

function App() {
  const [showIntro, setShowIntro] = useState(true);
  const location = useLocation();
  const lastIndex = useRef(0);
  const currentIndex = pageOrder.indexOf(location.pathname);
  const direction = currentIndex > lastIndex.current ? 'left' : 'right';
  lastIndex.current = currentIndex;

  if (showIntro) {
    return <Intro onFinish={() => setShowIntro(false)} />;
  }

  function getElement(Component) {
    return (
      <PageTransition direction={direction}>
        <Component />
      </PageTransition>
    );
  }

  return (
    <>
      <Navbar />
      <AnimatePresence mode="wait">
        <Routes location={location} key={location.pathname}>
          <Route path="/" element={getElement(Home)} />
          <Route path="/monitoring" element={getElement(Monitoring)} />
          <Route path="/parking" element={getElement(Parking)} />
          <Route path="/music" element={getElement(Music)} />
          <Route path="*" element={<Navigate to="/" />} />
        </Routes>
      </AnimatePresence>
    </>
  );
}

export default App;