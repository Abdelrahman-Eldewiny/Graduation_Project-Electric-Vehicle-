import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan, PointCloud2
from std_msgs.msg import Float64
import sensor_msgs_py.point_cloud2 as pc2
import laser_geometry.laser_geometry as lg
import numpy as np
import math
from std_msgs.msg import Header

class Lidar3DMapper(Node):
    def __init__(self):
        super().__init__('lidar_3d_mapper')
        self.laser_projector = lg.LaserProjection()
        self.current_angle_deg = 0.0
        self.accumulated_points = []

        self.create_subscription(LaserScan, '/scan', self.scan_callback, 10)
        self.create_subscription(Float64, '/angle', self.angle_callback, 10)
        self.cloud_pub = self.create_publisher(PointCloud2, '/lidar_3d_cloud', 10)

        self.timer = self.create_timer(0.5, self.publish_pointcloud)

    def angle_callback(self, msg):
        self.current_angle_deg = msg.data

    def scan_callback(self, msg):
        cloud_2d = self.laser_projector.projectLaser(msg)
        points_gen = pc2.read_points(cloud_2d, field_names=("x", "y", "z"), skip_nans=True)
        
        # Extract regular list of [x, y, z] floats
        points = np.array([[p[0], p[1], p[2]] for p in points_gen], dtype=np.float32)

        if points.shape[0] == 0:
            return

        angle_rad = math.radians(self.current_angle_deg)
        cos_a = math.cos(angle_rad)
        sin_a = math.sin(angle_rad)

        rotation_matrix = np.array([
            [ cos_a, 0, sin_a],
            [     0, 1,     0],
            [-sin_a, 0, cos_a]
        ], dtype=np.float32)

        transformed = points @ rotation_matrix.T
        self.accumulated_points.extend(transformed.tolist())

    def publish_pointcloud(self):
        if not self.accumulated_points:
            return

        header = Header()
        header.stamp = self.get_clock().now().to_msg()
        header.frame_id = 'base_link'

        cloud = pc2.create_cloud_xyz32(header, self.accumulated_points)
        self.cloud_pub.publish(cloud)

def main(args=None):
    rclpy.init(args=args)
    node = Lidar3DMapper()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()
