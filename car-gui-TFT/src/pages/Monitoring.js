import React, { useState, useEffect } from "react";
import {
  MdOutlineLightMode,
  MdHighlight,
  MdDoubleArrow,
} from "react-icons/md";
import "./Monitoring.css";

const ESP_IP = "192.168.4.1"; // ESP default IP in AP mode

const INDICATOR_ON = "#43b5d5";
const INDICATOR_GLOW = "0 0 17px #43b5d5cc";
const HEADLIGHT_ON = "#43b5d5";
const HEADLIGHT_GLOW = "0 0 17px #43b5d5cc";
const HIGH_ON = "#afe4ff";
const HIGH_GLOW = "0 0 22px #afe4ff";

// --- Send full state as JSON on every button press ---
function sendUpdate({ lowLight, highLight, leftIndicate, rightIndicate, hazard }) {
  const data = {
    web_front_light_state: lowLight ? 1 : 0,
    web_rear_light_state: highLight ? 1 : 0,
    web_left_flasher_state: leftIndicate ? 1 : 0,
    web_right_flasher_state: rightIndicate ? 1 : 0,
    web_flasher_state: hazard ? 1 : 0
  };
  fetch(`http://${ESP_IP}/update`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data)
  }).catch(() => {});
}

function HazardTriangle({ blinking, active }) {
  return (
    <svg viewBox="0 0 60 60" style={{
      width: "70%",
      height: "70%",
      display: "block",
      filter: blinking && active ? "drop-shadow(0 0 18px #ff2222dd)" : "none",
      opacity: blinking || !active ? 1 : 0.34,
      transition: "opacity 0.15s"
    }}>
      <polygon
        points="30,9 53,50 7,50"
        fill={active ? "#ff2222" : "#363636"}
        stroke="#fff"
        strokeWidth="3"
      />
      <text
        x="30"
        y="41"
        textAnchor="middle"
        fontWeight="bold"
        fontSize="31px"
        fill="#fff"
        style={{ userSelect: "none" }}
      >!</text>
    </svg>
  );
}

function useBlink(isOn, speed = 430) {
  const [show, setShow] = useState(true);
  useEffect(() => {
    if (!isOn) { setShow(true); return; }
    const interval = setInterval(() => setShow(v => !v), speed);
    return () => clearInterval(interval);
  }, [isOn, speed]);
  return show;
}

export default function Monitoring() {
  const NAV_BAR_HEIGHT = 90; // adjust to match your actual nav bar
  const [availH, setAvailH] = useState(window.innerHeight - NAV_BAR_HEIGHT);
  useEffect(() => {
    function handleResize() { setAvailH(window.innerHeight - NAV_BAR_HEIGHT); }
    window.addEventListener("resize", handleResize);
    return () => window.removeEventListener("resize", handleResize);
  }, []);

  const [lowLight, setLowLight] = useState(false);
  const [highLight, setHighLight] = useState(false);
  const [leftIndicate, setLeftIndicate] = useState(false);
  const [rightIndicate, setRightIndicate] = useState(false);
  const [hazard, setHazard] = useState(false);

  const hazardBlink = useBlink(hazard, 400);
  const leftBlink = useBlink(leftIndicate || hazard, 400);
  const rightBlink = useBlink(rightIndicate || hazard, 400);

  useEffect(() => { if (lowLight && highLight) setHighLight(false); }, [lowLight]);
  useEffect(() => { if (highLight && lowLight) setLowLight(false); }, [highLight]);
  useEffect(() => { if (hazard) { setLeftIndicate(false); setRightIndicate(false); } }, [hazard]);
  useEffect(() => { if (leftIndicate) { setRightIndicate(false); setHazard(false); } }, [leftIndicate]);
  useEffect(() => { if (rightIndicate) { setLeftIndicate(false); setHazard(false); } }, [rightIndicate]);

  // Button handlers: update state, then send full state as JSON to /update
  const toggleLow = () => {
    setLowLight(v => {
      const nv = !v;
      setTimeout(() => sendUpdate({
        lowLight: nv,
        highLight,
        leftIndicate,
        rightIndicate,
        hazard
      }), 0);
      return nv;
    });
  };
  const toggleHigh = () => {
    setHighLight(v => {
      const nv = !v;
      setTimeout(() => sendUpdate({
        lowLight,
        highLight: nv,
        leftIndicate,
        rightIndicate,
        hazard
      }), 0);
      return nv;
    });
  };
  const toggleLeft = () => {
    setLeftIndicate(v => {
      const nv = !v;
      setTimeout(() => sendUpdate({
        lowLight,
        highLight,
        leftIndicate: nv,
        rightIndicate,
        hazard
      }), 0);
      return nv;
    });
  };
  const toggleRight = () => {
    setRightIndicate(v => {
      const nv = !v;
      setTimeout(() => sendUpdate({
        lowLight,
        highLight,
        leftIndicate,
        rightIndicate: nv,
        hazard
      }), 0);
      return nv;
    });
  };
  const toggleHazard = () => {
    setHazard(v => {
      const nv = !v;
      setTimeout(() => sendUpdate({
        lowLight,
        highLight,
        leftIndicate,
        rightIndicate,
        hazard: nv
      }), 0);
      return nv;
    });
  };

  const btnSize = "clamp(54px, 13vw, 110px)";

  return (
    <div className="monitoring-above-nav-bg" style={{height: availH}}>
      <div className="monitoring-above-nav-center">
        <div className="monitoring-above-nav-area">
          <div className="monitoring-above-nav-row">
            <button
              className="monitoring-above-nav-btn"
              style={{ width: btnSize, height: btnSize }}
              aria-label="Low Beam"
              onClick={toggleLow}
            >
              <MdOutlineLightMode
                size="64%"
                style={{
                  width: "64%",
                  height: "64%",
                  color: lowLight ? HEADLIGHT_ON : "#b4bccc",
                  filter: lowLight ? `drop-shadow(${HEADLIGHT_GLOW})` : "none"
                }}
              />
            </button>
            <button
              className="monitoring-above-nav-btn"
              style={{ width: btnSize, height: btnSize }}
              aria-label="High Beam"
              onClick={toggleHigh}
            >
              <MdHighlight
                size="64%"
                style={{
                  width: "64%",
                  height: "64%",
                  color: highLight ? HIGH_ON : "#b4bccc",
                  filter: highLight ? `drop-shadow(${HIGH_GLOW})` : "none"
                }}
              />
            </button>
          </div>
          <div className="monitoring-above-nav-row">
            <button
              className="monitoring-above-nav-btn"
              style={{ width: btnSize, height: btnSize }}
              aria-label="Left Indicator"
              onClick={toggleLeft}
            >
              <MdDoubleArrow
                size="64%"
                style={{
                  width: "64%",
                  height: "64%",
                  transform: "rotate(180deg)",
                  color: (leftIndicate || hazard)
                    ? (leftBlink ? INDICATOR_ON : "#afe4ff")
                    : "#b4bccc",
                  filter: (leftIndicate || hazard)
                    ? `drop-shadow(${INDICATOR_GLOW})` : "none"
                }}
              />
            </button>
            <button
              className={`monitoring-above-nav-btn monitoring-above-nav-btn-hazard${hazard ? " active" : ""}`}
              style={{ width: btnSize, height: btnSize }}
              aria-label="Hazard"
              onClick={toggleHazard}
            >
              <HazardTriangle blinking={hazardBlink} active={hazard} />
            </button>
            <button
              className="monitoring-above-nav-btn"
              style={{ width: btnSize, height: btnSize }}
              aria-label="Right Indicator"
              onClick={toggleRight}
            >
              <MdDoubleArrow
                size="64%"
                style={{
                  width: "64%",
                  height: "64%",
                  color: (rightIndicate || hazard)
                    ? (rightBlink ? INDICATOR_ON : "#afe4ff")
                    : "#b4bccc",
                  filter: (rightIndicate || hazard)
                    ? `drop-shadow(${INDICATOR_GLOW})` : "none"
                }}
              />
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}