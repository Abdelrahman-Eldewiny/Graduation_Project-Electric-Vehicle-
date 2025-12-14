import RPi.GPIO as GPIO
import smbus2
import time

# ----------------- GPIO Setup -----------------
GPIO.setmode(GPIO.BCM)

in1 = 26
in2 = 19
in3 = 13
in4 = 6

GPIO.setup(in1, GPIO.OUT)
GPIO.setup(in2, GPIO.OUT)
GPIO.setup(in3, GPIO.OUT)
GPIO.setup(in4, GPIO.OUT)

def stop():
    GPIO.output(in1, GPIO.LOW)
    GPIO.output(in2, GPIO.LOW)
    GPIO.output(in3, GPIO.LOW)
    GPIO.output(in4, GPIO.LOW)

def rotate_right():
    GPIO.output(in1, GPIO.LOW)
    GPIO.output(in2, GPIO.HIGH)
    GPIO.output(in3, GPIO.LOW)
    GPIO.output(in4, GPIO.LOW)

# ----------------- IMU Setup -----------------
bus = smbus2.SMBus(1)
MPU_ADDR = 0x68

bus.write_byte_data(MPU_ADDR, 0x6B, 0)  # Wake up MPU6050

GYRO_SCALE = 131.0

def read_word_signed(addr, reg):
    high = bus.read_byte_data(addr, reg)
    low = bus.read_byte_data(addr, reg + 1)
    val = (high << 8) + low
    return val - 65536 if val > 32767 else val

def read_gyro_z():
    gyro_z = read_word_signed(MPU_ADDR, 0x47)
    return gyro_z / GYRO_SCALE

# ----------------- Rotation Logic -----------------

def rotate_right_until(angle_target_deg):
    print(f"🔄 Rotating right until reaching {angle_target_deg}°...")
    angle = 0.0
    last_time = time.time()

    rotate_right()
    try:
        while angle < angle_target_deg:
            current_time = time.time()
            dt = current_time - last_time
            last_time = current_time

            z_rate = read_gyro_z()  # degrees/s
            angle += z_rate * dt

            print(f"🧭 Angle: {angle:.2f}° | Rate: {z_rate:.2f}°/s")
            time.sleep(0.01)

    finally:
        stop()
        print(f"✅ Reached ~{angle:.2f}°")

# ----------------- Main -----------------

try:
    print("📦 Starting staged rotation test...")
    time.sleep(2)

    # Rotate 45° to the right
    rotate_right_until(45)

    time.sleep(1)

    # Rotate another 45° to reach 90°
    rotate_right_until(90)

except KeyboardInterrupt:
    print("\n🛑 Interrupted by user.")

finally:
    stop()
    GPIO.cleanup()
    print("🧹 GPIO cleanup complete.")

