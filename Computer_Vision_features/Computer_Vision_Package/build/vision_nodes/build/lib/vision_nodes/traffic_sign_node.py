import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2
from ultralytics import YOLO
import pyttsx3

class TrafficSignNode(Node):
    def __init__(self):
        super().__init__('traffic_sign_node')
        self.bridge = CvBridge()

        # Load model
        self.model = YOLO("/home/ae-programmer/runs/detect/train11/weights/best.pt")

        # Setup TTS
        self.engine = pyttsx3.init()
        self.engine.setProperty('rate', 150)

        self.class_names = [
            'Green Light', 'Red Light', 'Speed Limit 10', 'Speed Limit 100', 'Speed Limit 110', 
            'Speed Limit 120', 'Speed Limit 20', 'Speed Limit 30', 'Speed Limit 40', 
            'Speed Limit 50', 'Speed Limit 60', 'Speed Limit 70', 'Speed Limit 80', 
            'Speed Limit 90', 'Stop'
        ]

        self.custom_phrases = {
            "Green Light": "Green light, you can go",
            "Red Light": "Red light ahead, stop",
            "Stop": "Stop sign detected, stop now",
        }

        self.already_said = set()

        self.subscription = self.create_subscription(
            Image,
            "/image_raw2",
            self.image_callback,
            10
        )

    def image_callback(self, msg):
        frame = self.bridge.imgmsg_to_cv2(msg, "bgr8")
        results = self.model.predict(frame, conf=0.9, verbose=False)

        for result in results:
            boxes = result.boxes
            if boxes is not None:
                for box in boxes:
                    cls_id = int(box.cls[0])
                    cls_name = self.class_names[cls_id]

                    if cls_name not in self.already_said:
                        if "Speed Limit" in cls_name:
                            spoken_text = cls_name.replace("Speed Limit", "Speed limit")
                        else:
                            spoken_text = self.custom_phrases.get(cls_name, cls_name)

                        self.get_logger().info(f"Saying: {spoken_text}")
                        self.engine.say(spoken_text)
                        self.engine.runAndWait()
                        self.already_said.add(cls_name)

                    xyxy = box.xyxy[0].cpu().numpy().astype(int)
                    cv2.rectangle(frame, (xyxy[0], xyxy[1]), (xyxy[2], xyxy[3]), (0, 255, 0), 2)
                    cv2.putText(frame, cls_name, (xyxy[0], xyxy[1] - 10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)

        cv2.imshow("Traffic Sign Detection", frame)
        cv2.waitKey(1)

def main(args=None):
    rclpy.init(args=args)
    node = TrafficSignNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()
    cv2.destroyAllWindows()

if __name__ == '__main__':
    main()

