import React, { useRef, useEffect } from "react";
import "./Parking.css";

const TARGET_CAMERA_LABEL = "USB 2.0 Camera (1bcf:0c45)";

export default function Parking() {
  const videoRef = useRef(null);

  useEffect(() => {
    let stream;
    async function setupCamera() {
      try {
        // Request camera permission to reveal labels
        const tempStream = await navigator.mediaDevices.getUserMedia({ video: true });
        const devices = await navigator.mediaDevices.enumerateDevices();
        const videoDevices = devices.filter(d => d.kind === "videoinput");
        // Find the USB camera by label, else fallback to first available
        let target = videoDevices.find(d => d.label === TARGET_CAMERA_LABEL) || videoDevices[0];
        // Stop the temp stream
        tempStream.getTracks().forEach(track => track.stop());
        // Start the target camera
        if (target) {
          stream = await navigator.mediaDevices.getUserMedia({
            video: { deviceId: { exact: target.deviceId } }
          });
          if (videoRef.current) {
            videoRef.current.srcObject = stream;
          }
        }
      } catch (err) {
        // Optionally, you could show an error overlay here
      }
    }
    setupCamera();
    return () => {
      if (videoRef.current && videoRef.current.srcObject) {
        videoRef.current.srcObject.getTracks().forEach(track => track.stop());
        videoRef.current.srcObject = null;
      }
    };
  }, []);

  return (
    <div className="parking-cam-video-only-wrap">
      <video
        ref={videoRef}
        autoPlay
        playsInline
        muted
        className="parking-cam-video-only"
      />
    </div>
  );
}