import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2
import mediapipe as mp
import numpy as np
import time

EAR_THRESHOLD = 0.25  # Eyes closed when EAR drops below this

class EyeStateDetectorNode(Node):
    def __init__(self):
        super().__init__("eye_state_detector")
        self.bridge = CvBridge()
        self.closed_start_time = None  # Timestamp when eyes first close

        # Mediapipe setup
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(refine_landmarks=True, max_num_faces=1)
        
        self.subscription = self.create_subscription(
            Image,
            "/image_raw1",
            self.image_callback,
            10
        )

    def image_callback(self, msg):
        frame = self.bridge.imgmsg_to_cv2(msg, "bgr8")
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.face_mesh.process(rgb)

        if results.multi_face_landmarks:
            for face_landmarks in results.multi_face_landmarks:
                landmarks = face_landmarks.landmark
                h, w, _ = frame.shape

                LEFT_EYE = [33, 160, 158, 133, 153, 144]
                RIGHT_EYE = [263, 387, 385, 362, 380, 373]

                left_eye = [(int(landmarks[i].x * w), int(landmarks[i].y * h)) for i in LEFT_EYE]
                right_eye = [(int(landmarks[i].x * w), int(landmarks[i].y * h)) for i in RIGHT_EYE]

                left_ear = self.compute_ear(left_eye)
                right_ear = self.compute_ear(right_eye)
                avg_ear = (left_ear + right_ear) / 2.0

                if avg_ear < EAR_THRESHOLD:
                    # Eyes are closed
                    if self.closed_start_time is None:
                        self.closed_start_time = time.time()
                    elapsed = time.time() - self.closed_start_time

                    if elapsed >= 6.0:
                        message = "park it to the right line"
                        color = (0, 0, 255)
                    elif elapsed >= 4.0:
                        message = "long nap - loud buzzer"
                        color = (0, 165, 255)
                    elif elapsed >= 2.0:
                        message = "little nap - low buzzer"
                        color = (0, 255, 255)
                    else:
                        message = ""
                        color = (255, 255, 255)

                    if message:
                        cv2.putText(frame, message, (30, 60), cv2.FONT_HERSHEY_SIMPLEX, 1.2, color, 3)

                else:
                    # Eyes are open again
                    self.closed_start_time = None

                # Draw eye landmarks (optional)
                for (x, y) in left_eye + right_eye:
                    cv2.circle(frame, (x, y), 2, (0, 255, 0), -1)

        cv2.imshow("Eye State Detection", frame)
        cv2.waitKey(1)

    def compute_ear(self, eye):
        A = np.linalg.norm(np.array(eye[1]) - np.array(eye[5]))
        B = np.linalg.norm(np.array(eye[2]) - np.array(eye[4]))
        C = np.linalg.norm(np.array(eye[0]) - np.array(eye[3]))
        return (A + B) / (2.0 * C)

def main(args=None):
    rclpy.init(args=args)
    node = EyeStateDetectorNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
