from flask import Flask, Response
import cv2

app = Flask(__name__)

camera_index = 6  # Change to your camera (0 = /dev/video0, 1 = /dev/video1, etc.)
cap = cv2.VideoCapture(camera_index)

def generate_frames():
    while True:
        success, frame = cap.read()
        if not success:
            break
        else:
            # Resize if you want (e.g., frame = cv2.resize(frame, (640, 480)))
            ret, buffer = cv2.imencode('.jpg', frame)
            frame = buffer.tobytes()
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/')
def index():
    return "Camera server running. Open /video_feed"

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=8080)

