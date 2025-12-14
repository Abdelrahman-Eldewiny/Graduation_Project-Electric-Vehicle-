import rclpy
from rclpy.node import Node
from example_interfaces.msg import Int64
import RPi.GPIO as GPIO
import time
from std_msgs.msg import Int64, Float64

class DualStepperControlNode(Node):
    def __init__(self):
        super().__init__('dual_stepper_control_node')
        
        # Pins for motor 1
        self.M1_DIR_PIN = 20
        self.M1_STEP_PIN = 21
        
        # Pins for motor 2
        self.M2_DIR_PIN = 13
        self.M2_STEP_PIN = 19
        
        # GPIO setup
        GPIO.setmode(GPIO.BCM)
        GPIO.setup(self.M1_DIR_PIN, GPIO.OUT)
        GPIO.setup(self.M1_STEP_PIN, GPIO.OUT)
        GPIO.setup(self.M2_DIR_PIN, GPIO.OUT)
        GPIO.setup(self.M2_STEP_PIN, GPIO.OUT)

        self.STEPS_PER_REV = 1600  # 360 degrees = 1600 steps
	
        self.motor1_steps = 0
        self.motor1_direction = True  
        self.motor2_steps = 0
        self.motor2_direction = True
        
        # Publishers
        self.m1_steps_publisher = self.create_publisher(Int64, '/motor1/steps', 10)
        self.m2_steps_publisher = self.create_publisher(Int64, '/motor2/steps', 10)

        self.get_logger().info("Dual Stepper Control Node Initialized")
        
        self.angle_publisher = self.create_publisher(Float64, 'angle', 10)


    """
        @Brief  :Moves a stepper motor and publishes the steps executed.

        @Param  :param dir_pin: Pin controlling the motor's direction
        	:param step_pin: Pin controlling the motor's steps
        	:param steps: Number of steps to move the motor
        	:param direction: Direction to move the motor (True: Clockwise, False: Counter-clockwise)
        	:param delay: Delay between steps
        	:param publisher: Publisher to send the step count
    """   
    def move_motor(self, dir_pin, step_pin, steps, direction, delay, publisher):
        GPIO.output(dir_pin, GPIO.HIGH if direction else GPIO.LOW)
        for step in range(steps):
            GPIO.output(step_pin, GPIO.HIGH)
            time.sleep(delay)
            GPIO.output(step_pin, GPIO.LOW)
            time.sleep(delay)
            
            # Publish the current step
            step_msg = Int64()
            step_msg.data = step + 1 
            publisher.publish(step_msg)
            angle = (step + 1) * 0.225  # degrees
            angle_msg = Float64()
            angle_msg.data = angle
            self.angle_publisher.publish(angle_msg)

            # Log message
            log_msg = f"Step {step + 1} executed successfully. Angle: {angle:.2f}°"
            self.get_logger().info(log_msg)

            # Log the step and angle
            log_msg = f"Step {step + 1} executed successfully. Angle: {angle:.2f}°"
            self.get_logger().info(log_msg)
		
            if dir_pin == self.M1_DIR_PIN:
                self.motor1_steps += 1 if direction else -1
                self.motor1_direction = direction
            elif dir_pin == self.M2_DIR_PIN:
                self.motor2_steps += 1 if direction else -1
                self.motor2_direction = direction


    """
        @Brief  :Moves the specified motor 180 degrees in one direction and back.

        @Param  :param dir_pin: Pin controlling the motor's direction
        	:param step_pin: Pin controlling the motor's steps
        	:param delay: Delay between steps
        	:param publisher: Publisher to send the step count
    """
    def move_motor_180_degrees(self, dir_pin, step_pin, delay, publisher):
        steps1 = self.STEPS_PER_REV   # 360
        steps2 = self.STEPS_PER_REV # 360
        self.move_motor(dir_pin, step_pin, steps1, True, delay, publisher)  # Clockwise
        self.move_motor(dir_pin, step_pin, steps1, False, delay, publisher)  # Counter-clockwise


    """
        @Brief  :Moves the motor back to its home position (initial position).

        @Param  :param dir_pin: Pin controlling the motor's direction
        	:param step_pin: Pin controlling the motor's steps
        	:param delay: Delay between steps
        	:param publisher: Publisher to send the step count
    """
    def move_motor_to_home(self, dir_pin, step_pin, delay, publisher):
        if dir_pin == self.M1_DIR_PIN:
            steps_to_return = abs(self.motor1_steps)
            return_direction = not self.motor1_direction if self.motor1_steps > 0 else self.motor1_direction
            self.motor1_steps = 0
        elif dir_pin == self.M2_DIR_PIN:
            steps_to_return = abs(self.motor2_steps)
            return_direction = not self.motor2_direction if self.motor2_steps > 0 else self.motor2_direction
            self.motor2_steps = 0
        else:
            return

        # Move the motor back
        self.move_motor(dir_pin, step_pin, steps_to_return, return_direction, delay, publisher)


    """
        @Brief  :Moves motor 1 by 30 degrees and motor 2 by 90 degrees.

        @Param  :param delay: Delay between steps
    """
    def move_motors_custom(self, delay):
        steps_motor1 = self.STEPS_PER_REV // 12  # 30 degrees
        steps_motor2 = self.STEPS_PER_REV // 4   # 90 degrees
        self.move_motor(self.M1_DIR_PIN, self.M1_STEP_PIN, steps_motor1, True, delay, self.m1_steps_publisher)
        self.move_motor(self.M2_DIR_PIN, self.M2_STEP_PIN, steps_motor2, True, delay, self.m2_steps_publisher)


    """
        @Brief  :Resets all motors to their initial position (home).

        @Param  :param delay: Delay between steps
    """
    def reset_all_motors(self, delay):
        self.move_motor_to_home(self.M1_DIR_PIN, self.M1_STEP_PIN, delay, self.m1_steps_publisher)
        self.move_motor_to_home(self.M2_DIR_PIN, self.M2_STEP_PIN, delay, self.m2_steps_publisher)


    """
        @Brief  :Cleans up GPIO and shuts down the node.
    """
    def destroy_node(self):
        GPIO.cleanup()
        super().destroy_node()

def main(args=None):
    rclpy.init(args=args)
    node = DualStepperControlNode()
    
    try:
        while True:
            node.get_logger().info("Moving motor 1: 180 degrees")
            node.move_motor_180_degrees(node.M2_DIR_PIN, node.M2_STEP_PIN, 0.01, node.m1_steps_publisher)
            time.sleep(3)

            """node.get_logger().info("Resetting motor 1 to home")
            node.move_motor_to_home(node.M1_DIR_PIN, node.M1_STEP_PIN, 0.0001, node.m1_steps_publisher)
            time.sleep(5)"""

            """ node.get_logger().info("Moving motor 2: 90 degrees and motor 1: 30 degrees")
            node.move_motors_custom(0.01)"""
          

            """node.get_logger().info("Resetting all motors to home position")
            node.reset_all_motors(0.001)
            time.sleep(5)"""
        
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
