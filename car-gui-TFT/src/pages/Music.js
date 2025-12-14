import React, { useEffect, useRef, useState } from "react";
import { FaPlay, FaPause, FaStepForward, FaStepBackward } from "react-icons/fa";
import "./Music.css";

export default function Music() {
  const NAV_BAR_HEIGHT = 90; // Change if your nav has a different height
  const audioRef = useRef(null);
  const [playlist, setPlaylist] = useState([]);
  const [current, setCurrent] = useState(0);
  const [playing, setPlaying] = useState(false);
  const [progress, setProgress] = useState(0);
  const [availH, setAvailH] = useState(window.innerHeight - NAV_BAR_HEIGHT);

  useEffect(() => {
    function handleResize() {
      setAvailH(window.innerHeight - NAV_BAR_HEIGHT);
    }
    window.addEventListener("resize", handleResize);
    return () => window.removeEventListener("resize", handleResize);
  }, []);

  useEffect(() => {
    fetch("/musics/playlist.json")
      .then(res => res.json())
      .then(data => setPlaylist(data))
      .catch(() => setPlaylist([]));
  }, []);

  useEffect(() => {
    if (audioRef.current) {
      if (playing) audioRef.current.play();
      else audioRef.current.pause();
    }
  }, [playing, current]);

  const playNext = () => setCurrent(c => (c + 1) % playlist.length);
  const playPrev = () => setCurrent(c => (c - 1 + playlist.length) % playlist.length);

  const onEnded = () => {
    if (playlist.length > 1) playNext();
    else setPlaying(false);
    setProgress(0);
  };

  const onTimeUpdate = () => {
    if (audioRef.current) {
      setProgress(audioRef.current.currentTime / audioRef.current.duration || 0);
    }
  };

  return (
    <div
      className="music-outer-center"
      style={{ height: availH }}
    >
      <div className="music-card">
        {playlist.length === 0 ? (
          <div className="music-drop-text">
            <div>
              No music found. Place <b>.mp3</b> files in <b>public/musics/</b> and list them in <b>playlist.json</b>.
            </div>
          </div>
        ) : (
          <>
            <div className="music-title">{playlist[current]}</div>
            <audio
              ref={audioRef}
              src={`/musics/${playlist[current]}`}
              autoPlay={playing}
              onEnded={onEnded}
              onTimeUpdate={onTimeUpdate}
              onLoadedMetadata={onTimeUpdate}
              preload="auto"
              style={{ display: "none" }}
            />
            <div className="music-controls">
              <button onClick={playPrev} className="music-btn" disabled={playlist.length < 2}>
                <FaStepBackward size={28} />
              </button>
              <button onClick={() => setPlaying(p => !p)} className="music-btn">
                {playing ? <FaPause size={32} /> : <FaPlay size={32} />}
              </button>
              <button onClick={playNext} className="music-btn" disabled={playlist.length < 2}>
                <FaStepForward size={28} />
              </button>
            </div>
            <div className="music-progress-wrap">
              <div className="music-progress-bar" style={{ width: `${progress * 100}%` }} />
            </div>
            <div style={{ fontSize: 13, color: "#aaa", marginTop: 8 }}>
              Song {current + 1} / {playlist.length}
            </div>
          </>
        )}
      </div>
    </div>
  );
}