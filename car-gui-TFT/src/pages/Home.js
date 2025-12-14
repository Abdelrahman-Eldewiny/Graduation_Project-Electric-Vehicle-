import React, { useState } from "react";
import Lottie from "lottie-react";
import carAnimation from "../assets/light-theme-5UtHjSlxfJ.json";
import parkingAnimation from "../assets/parking.json";
import Navbar from "../components/Navbar";
import { MdThermostat, MdBatteryFull } from "react-icons/md";
import { MdArrowBack } from "react-icons/md";
import './Home.css';

const ESP_IP = "192.168.4.1"; // ESP default IP in AP mode

const speed = 72;
const maxSpeed = 220;
const battery = 82;
const temp = 26;

// Helper for circular gauge
function polarToXY(cx, cy, r, angle) {
  const rad = (angle - 90) * Math.PI / 180;
  return [cx + r * Math.cos(rad), cy + r * Math.sin(rad)];
}

function CarLeftPanelFlexbox({ speed, maxSpeed, battery, temp }) {
  // Ring is always sized to container (responsive)
  const ringBox = 100; // SVG viewbox size
  const ringStroke = 7;
  const ringRadius = (ringBox - ringStroke) / 2;
  const cx = ringBox / 2;
  const cy = ringBox / 2;
  const circ = 2 * Math.PI * ringRadius;
  const progress = Math.max(0, Math.min(speed / maxSpeed, 1));
  const offset = circ * (1 - progress);

  // minimal ticks for style
  const ticks = [];
  for (let i = 0; i < 10; i++) {
    const angle = i * 18 + 18;
    const [x1, y1] = polarToXY(cx, cy, ringRadius - 4, angle);
    const [x2, y2] = polarToXY(cx, cy, ringRadius - 1.5, angle);
    ticks.push(<line key={i} x1={x1} y1={y1} x2={x2} y2={y2} className="cool-speed-tick" />);
  }

  return (
    <section className="left-panel-flexbox">
      <div className="left-panel-flexbox-top">
        <div className="flex-chip">
          <MdBatteryFull className="flex-chip-icon" />
          <div className="flex-chip-label">Battery</div>
          <div className="flex-chip-value">{battery}%</div>
        </div>
        <div className="flex-chip">
          <MdThermostat className="flex-chip-icon" />
          <div className="flex-chip-label">Temp</div>
          <div className="flex-chip-value">{temp}°C</div>
        </div>
      </div>
      <div className="left-panel-flexbox-bottom">
        <div className="cool-speed-ring-holder">
          <svg
            className="cool-speed-ring-svg"
            width="100%"
            height="100%"
            viewBox={`0 0 ${ringBox} ${ringBox}`}
          >
            {/* Background ring */}
            <circle
              cx={cx}
              cy={cy}
              r={ringRadius}
              fill="none"
              stroke="#233545"
              strokeWidth={ringStroke}
            />
            {/* Neon progress ring */}
            <circle
              cx={cx}
              cy={cy}
              r={ringRadius}
              fill="none"
              stroke="url(#speedNeonGrad)"
              strokeWidth={ringStroke}
              strokeDasharray={circ}
              strokeDashoffset={offset}
              strokeLinecap="butt"  // FIX: use "butt" to avoid cut!
              style={{ filter: "drop-shadow(0 0 6px #10efb6bb)" }}
              transform={`rotate(-90 ${cx} ${cy})`}
            />
            {/* Minimal ticks */}
            {ticks}
            <defs>
              <linearGradient id="speedNeonGrad" x1="0" y1="0" x2={ringBox} y2={ringBox} gradientUnits="userSpaceOnUse">
                <stop offset="0%" stopColor="#43b5d5" />
                <stop offset="100%" stopColor="#10efb6" />
              </linearGradient>
            </defs>
          </svg>
          <div className="cool-speed-ring-number">
            <span>{speed}</span>
            <span className="cool-speed-ring-unit">km/h</span>
          </div>
        </div>
      </div>
    </section>
  );
}

export default function Home() {
  const navHeight = 90;
  const sectionHeight = `calc(100vh - ${navHeight}px)`;
  const [parkingFullscreen, setParkingFullscreen] = useState(false);
  const [parkingClosing, setParkingClosing] = useState(false);

  const handleParkingOpen = () => {
    setParkingFullscreen(true);
    setParkingClosing(false);
    fetch(`http://${ESP_IP}/parking`).catch(() => {});
  };

  const handleParkingClose = () => {
    setParkingClosing(true);
    setTimeout(() => {
      setParkingFullscreen(false);
      setParkingClosing(false);
    }, 2000);
  };

  return (
    <div className="app-main">
      <div className={`main-sections${parkingFullscreen ? ' slide-left' : ''}`} style={{ height: sectionHeight }}>
        <CarLeftPanelFlexbox speed={speed} maxSpeed={maxSpeed} battery={battery} temp={temp} />
        <div className="main-section-divider"></div>
        <div className="center-car-animation">
          <Lottie
            animationData={carAnimation}
            loop={true}
            style={{
              width: "94%",
              height: "94%",
              maxWidth: "100%",
              maxHeight: sectionHeight,
            }}
          />
        </div>
        <div className="main-section-divider"></div>
        <div className="right-parking-fill">
          <div
            className="parking-lottie-big-round-fixed"
            onClick={handleParkingOpen}
            style={{ cursor: "pointer" }}
            title="Click to expand"
          >
            <Lottie
              animationData={parkingAnimation}
              loop={true}
              style={{
                width: "100%",
                height: "100%",
                borderRadius: "60px"
              }}
            />
          </div>
        </div>
      </div>
      {parkingFullscreen && (
        <div className="parking-slide-overlay">
          <div className="parking-slide-bg" />
          <button className="parking-arrow-btn" onClick={handleParkingClose}>
            <MdArrowBack size={34} />
          </button>
          <div className={`parking-slide-animation${parkingClosing ? " parking-slide-out" : ""}`}>
            <Lottie
              animationData={parkingAnimation}
              loop={true}
              style={{
                width: "min(60vw, 80vh)",
                height: "min(60vw, 80vh)",
                maxWidth: "92vw",
                maxHeight: "88vh"
              }}
            />
          </div>
        </div>
      )}
      <Navbar />
    </div>
  );
}