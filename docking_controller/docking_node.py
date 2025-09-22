import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from sensor_msgs.msg import LaserScan
from tf2_ros import Buffer, TransformListener, TransformException

class DockingNode(Node):
    def __init__(self):
        super().__init__('docking_node')
        self.publisher = self.create_publisher(Twist, 'cmd_vel', 10)
        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)
        self.scan_sub = self.create_subscription(LaserScan, 'scan', self.scan_callback, 10)
        self.obstacle_detected = False
        self.timer = self.create_timer(0.1, self.timer_callback)

    def scan_callback(self, msg: LaserScan):
        ranges = msg.ranges
        n = len(ranges)
        front_arc = ranges[n//2 - 10 : n//2 + 10]  # 20 degree front arc
        min_distance = min([d for d in front_arc if d > msg.range_min and d < msg.range_max], default=float('inf'))
        
        # Smaller threshold allows closer docking approach
        self.obstacle_detected = min_distance < 0.3

    def timer_callback(self):
        try:
            trans = self.tf_buffer.lookup_transform('base_footprint', 'ar_marker', rclpy.time.Time())
            dx = trans.transform.translation.x
            dy = trans.transform.translation.y

            cmd = Twist()

            if self.obstacle_detected:
                self.get_logger().info('Obstacle detected! Slow down and avoid.')

                # Slow or stop linear, rotate to avoid obstacle
                cmd.linear.x = 0.0
                cmd.angular.z = 0.3

            else:
                self.get_logger().info(f"dx: {dx:.2f}, dy: {dy:.2f}")

                # Move forward slowly if far
                if abs(dx) > 0.1:
                    cmd.linear.x = 0.07 if dx > 0 else -0.07
                else:
                    cmd.linear.x = 0.0

                # Turn towards target smoothly
                if abs(dy) > 0.05:
                    cmd.angular.z = -0.2 if dy > 0 else 0.2
                else:
                    cmd.angular.z = 0.0

                # Stop if close enough
                if abs(dx) < 0.1 and abs(dy) < 0.05:
                    self.get_logger().info('Docking complete. Stopping.')
                    cmd.linear.x = 0.0
                    cmd.angular.z = 0.0
                    self.publisher.publish(cmd)
                    self.timer.cancel()
                    return

            self.get_logger().info(f"Publishing cmd: linear_x={cmd.linear.x}, angular_z={cmd.angular.z}")
            self.publisher.publish(cmd)

        except TransformException as e:
            self.get_logger().info(f'Waiting for transform: {e}')

def main(args=None):
    rclpy.init(args=args)
    node = DockingNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()

