import RPi.GPIO as GPIO
import time

# ----------------- GPIO Setup -----------------
GPIO.setmode(GPIO.BCM)

# Motor Pins (C and D motors)
in1 = 26
in2 = 19
in3 = 13
in4 = 6

# Ultrasonic Sensor Pins
TRIG_RIGHT = 14
ECHO_RIGHT = 15

TRIG_FRONT = 23
ECHO_FRONT = 24

TRIG_REAR = 2
ECHO_REAR = 3

# Constants
speed = 35  # cm/s
car_width = 14  # cm
car_length = 22  # cm
r_car_zone = 20  # required side distance to detect free space
time_1cm = 1 / speed  # time to travel 1 cm

# Motor GPIO setup
GPIO.setup(in1, GPIO.OUT)
GPIO.setup(in2, GPIO.OUT)
GPIO.setup(in3, GPIO.OUT)
GPIO.setup(in4, GPIO.OUT)

# Ultrasonic GPIO setup
GPIO.setup(TRIG_RIGHT, GPIO.OUT)
GPIO.setup(ECHO_RIGHT, GPIO.IN)

GPIO.setup(TRIG_FRONT, GPIO.OUT)
GPIO.setup(ECHO_FRONT, GPIO.IN)

GPIO.setup(TRIG_REAR, GPIO.OUT)
GPIO.setup(ECHO_REAR, GPIO.IN)

# ----------------- Helper Functions -----------------

def measure_distance(trig, echo):
    GPIO.output(trig, False)
    time.sleep(0.0001)

    GPIO.output(trig, True)
    time.sleep(0.00001)
    GPIO.output(trig, False)

    while GPIO.input(echo) == 0:
        pulse_start = time.time()
    while GPIO.input(echo) == 1:
        pulse_end = time.time()

    duration = pulse_end - pulse_start
    distance = duration * 17150  # Convert to cm
    return round(distance, 2)

def measure_right_distance():
    return measure_distance(TRIG_RIGHT, ECHO_RIGHT)

def measure_front_distance():
    return measure_distance(TRIG_FRONT, ECHO_FRONT)

def measure_rear_distance():
    return measure_distance(TRIG_REAR, ECHO_REAR)

def move_forward():
    GPIO.output(in1, GPIO.LOW)
    GPIO.output(in2, GPIO.HIGH)
    GPIO.output(in3, GPIO.LOW)
    GPIO.output(in4, GPIO.HIGH)

def move_backward():
    GPIO.output(in1, GPIO.HIGH)
    GPIO.output(in2, GPIO.LOW)
    GPIO.output(in3, GPIO.HIGH)
    GPIO.output(in4, GPIO.LOW)

def stop():
    GPIO.output(in1, GPIO.LOW)
    GPIO.output(in2, GPIO.LOW)
    GPIO.output(in3, GPIO.LOW)
    GPIO.output(in4, GPIO.LOW)

# ----------------- Final Adjustment After Parking -----------------

def center_car_in_parking():
    print("📏 Centering car between front and rear...")

    tolerance = 2  # cm
    for _ in range(10):
        front = measure_front_distance()
        rear = measure_rear_distance()
        print(f"🔍 Front: {front} cm | Rear: {rear} cm")

        diff = front - rear

        if abs(diff) <= tolerance:
            print("✅ Car centered between obstacles.")
            break
        elif diff > 0:
            print("🔁 Too close to rear → Moving forward")
            move_forward()
            time.sleep(0.2)
        else:
            print("🔁 Too close to front → Moving backward")
            move_backward()
            time.sleep(0.2)

        stop()
        time.sleep(0.2)

# ----------------- Parking Sequence -----------------

def start_parking():
    print("🅿️ Starting parking sequence...")
    stop()
    time.sleep(0.5)

    # Turn right while reversing
    print("↩️ Turning while reversing...")
    GPIO.output(in1, GPIO.LOW)
    GPIO.output(in2, GPIO.LOW)
    GPIO.output(in3, GPIO.LOW)
    GPIO.output(in4, GPIO.HIGH)
    time.sleep(0.5)

    # Reverse straight
    print("↩️ Reversing...")
    move_backward()
    time.sleep(1)

    # Turn right to straighten
    print("↪️ Turning right...")
    GPIO.output(in1, GPIO.LOW)
    GPIO.output(in2, GPIO.HIGH)
    GPIO.output(in3, GPIO.LOW)
    GPIO.output(in4, GPIO.LOW)
    time.sleep(0.65)

    # Final reverse
    print("↩️ Reversing to align...")
    move_backward()
    time.sleep(0.2)

    stop()
    print("✅ Basic parking done.")

    # Center the car using front and rear sensors
    center_car_in_parking()
    print("✅ Car fully parked and centered.")

# ----------------- Main Logic -----------------

try:
    print("🚗 Starting car...")
    r_reading_0 = None
    r_reading_1 = None
    free_start_time = None
    is_parking_started = False

    while True:
        distance = measure_right_distance()
        print(f"📏 Side Distance: {distance} cm")

        if not is_parking_started:
            # Step 1: detect a car or wall on the right
            if distance <= r_car_zone and r_reading_0 is None:
                r_reading_0 = distance
                print("🚧 Car or wall detected. Possible start of gap.")

            # Step 2: detect free space after the car
            elif distance > r_car_zone and r_reading_0 is not None and r_reading_1 is None:
                r_reading_1 = distance
                free_start_time = time.time()
                print("🟩 Free space detected!")

            # Step 3: check if the free space is big enough
            elif r_reading_0 is not None and r_reading_1 is not None:
                elapsed = time.time() - free_start_time
                space_width = r_reading_1 - r_reading_0
                print(f"📐 Width diff: {space_width:.2f} cm | 🕒 Time: {elapsed:.2f}s")

                if space_width >= r_car_zone and elapsed >= 0.9:
                    print("✅ Valid parking space found. Parking now...")
                    stop()
                    is_parking_started = True
                    start_parking()
                    break
                elif elapsed >= 1.5:
                    print("❌ Space too short. Resetting scan...")
                    r_reading_0 = None
                    r_reading_1 = None
                    free_start_time = None

            move_forward()

        time.sleep(0.05)

except KeyboardInterrupt:
    print("\n🛑 Interrupted by user.")

finally:
    stop()
    GPIO.cleanup()
    print("🧹 GPIO cleanup complete.")

