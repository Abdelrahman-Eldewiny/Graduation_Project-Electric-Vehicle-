import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import tkinter as tk
from tkinter import Label, Button, filedialog
from PIL import Image as PILImage, ImageTk
import threading
import time
import cv2
import os
import sys
import atexit
import random
import pygame

# Detect Raspberry Pi for GPIO
is_raspberry = sys.platform.startswith('linux') and 'arm' in sys.platform

if is_raspberry:
    import RPi.GPIO as GPIO
    GPIO.setmode(GPIO.BCM)
else:
    class GPIO_Mock:
        BCM = None
        OUT = None
        HIGH = 1
        LOW = 0
        def setmode(self, mode): pass
        def setup(self, pin, mode): pass
        def output(self, pin, state): print(f"GPIO[{pin}] = {state}")
        def input(self, pin): return 0
        def cleanup(self): print("GPIO.cleanup()")
    GPIO = GPIO_Mock()

class SmartGuiNode(Node):
    def __init__(self):
        super().__init__('smart_gui_node')
        self.bridge = CvBridge()
        self.subscription = self.create_subscription(Image, '/image_raw3', self.image_callback, 10)

        self.cv_image = None
        self.running = False
        self.root = tk.Tk()
        self.root.title("Smart Car GUI")
        self.root.geometry("800x480")
        self.root.configure(bg="black")
        self.root.protocol("WM_DELETE_WINDOW", self.shutdown)

        self.orientation = "landscape"
        self.speed_var = tk.StringVar()
        self.temp_var = tk.StringVar()
        self.frames = {}

        # Path to image folder
        self.img_path = "/home/ae-programmer/new/Full_Project/install/vision_nodes/share/vision_nodes/images"
        self.bg_img = self.load_bg("car_background.JPG")

        # GPIO pins setup
        self.PINS = {
            "front_right": 17, "front_left": 18, "back_right": 27, "back_left": 22,
            "brake": 23, "motor_forward": 5, "motor_backward": 6, "motor_left": 13, "motor_right": 19
        }
        for pin in self.PINS.values():
            GPIO.setup(pin, GPIO.OUT)
            GPIO.output(pin, GPIO.LOW)

        # Create GUI components
        self.video_label = Label(self.root)
        self.video_label.place(x=0, y=0)

        for name in ["main"]:
            self.frames[name] = self.create_main_frame()
            self.frames[name].place(x=0, y=0)

        self.root.after(100, self.update_data)
        self.root.mainloop()

    def load_bg(self, filename):
        path = os.path.join(self.img_path, filename)
        if os.path.exists(path):
            img = PILImage.open(path).resize((800, 480))
            return ImageTk.PhotoImage(img)
        return None

    def image_callback(self, msg):
        if self.running:
            self.cv_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')

    def update_camera_view(self):
        if self.running and self.cv_image is not None:
            img = cv2.resize(self.cv_image, (800, 480))
            img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            imgtk = ImageTk.PhotoImage(PILImage.fromarray(img))
            self.video_label.imgtk = imgtk
            self.video_label.config(image=imgtk)
        self.root.after(30, self.update_camera_view)

    def start_camera_stream(self):
        self.running = True
        self.update_camera_view()

    def update_data(self):
        self.speed_var.set("30 km/h")
        self.temp_var.set(f"{random.uniform(20.0, 40.0):.1f} °C")
        self.root.after(1000, self.update_data)

    def create_main_frame(self):
        frame = tk.Frame(self.root, width=800, height=480, bg="black")
        if self.bg_img:
            Label(frame, image=self.bg_img).place(x=0, y=0, relwidth=1, relheight=1)

        left_frame = tk.Frame(frame, bg="black")
        left_frame.place(x=100, rely=0.5, anchor="w")

        def load_icon(name): return ImageTk.PhotoImage(PILImage.open(os.path.join(self.img_path, name)).resize((110, 110)))

        btn_cam = Button(left_frame, text="📷 Camera", command=self.start_camera_stream,
                         font=("Arial", 14), bg="gray20", fg="white", activebackground="gray40", cursor="hand2")
        btn_cam.grid(row=0, column=0, padx=10, pady=10)

        btn_orient = Button(left_frame, text="🔄 Rotate", command=self.toggle_orientation,
                            font=("Arial", 14), bg="gray20", fg="white", activebackground="gray40", cursor="hand2")
        btn_orient.grid(row=1, column=0, padx=10, pady=10)

        right_frame = tk.Frame(frame, bg="black")
        right_frame.place(x=650, rely=0.5, anchor="e")

        Label(right_frame, textvariable=self.speed_var, font=("Arial", 32), fg="white", bg="black").pack(pady=10)
        Label(right_frame, textvariable=self.temp_var, font=("Arial", 28), fg="white", bg="black").pack()

        return frame

    def toggle_orientation(self):
        self.orientation = "portrait" if self.orientation == "landscape" else "landscape"
        new_size = "480x800" if self.orientation == "portrait" else "800x480"
        self.root.geometry(new_size)

    def shutdown(self):
        self.running = False
        GPIO.cleanup()
        self.destroy_node()
        rclpy.shutdown()
        self.root.destroy()

def main(args=None):
    rclpy.init(args=args)
    node = SmartGuiNode()

if __name__ == "__main__":
    main()

