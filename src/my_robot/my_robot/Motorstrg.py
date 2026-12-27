import math
import rclpy
import numpy as np
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist, TwistStamped


class MotorController(Node):
    def __init__(self):
        super().__init__('motor_controller')
        self.declare_parameter('max_lin', 0.22) # Fahrt
        self.declare_parameter('max_ang', 2.84) # fahrt
        self.declare_parameter('timeout', 0.5) # timeout
        self.declare_parameter('sec_distance', 0.25) # bevor man gegen die wand fährt
        self.linear = 0.0
        self.angular = 0.0
        self.time_bevor_last_msg = None
        self.wall_detected = False

        
        self.subscription = self.create_subscription(Twist, '/cmd_vel_key', self.listener_callback, 10)
        self.subscription_scan = self.create_subscription(LaserScan, '/scan', self.listener_callback_scan, qos_profile_sensor_data)
        self.publisher_ = self.create_publisher(TwistStamped, '/cmd_vel', 10)
        self.timer = self.create_timer(0.1, self.timer_callback)

    def tasten(self,msg):
        self.get_logger().info(f'linear x:"{msg.linear.x} angular z: {msg.angular.z}"')

        self.time_bevor_last_msg= self.get_clock().now()

        linear = msg.linear.x
        if linear > self.max_lin:
            linear = self.max_lin
        elif linear < -self.max_lin:
            linear = -self.max_lin

        angular = msg.angular.z
        if angular > self.max_ang:
            angular = self.max_ang
        elif angular < -self.max_ang:
            angular = -self.max_ang

        self.linear = linear
        self.angular = angular

        


    def scan(self,msg):
        self.get_logger().info(f'Anzahl: {len(msg.ranges)}, min_winkel: {msg.angle_min:.2f}, inc: {msg.angle_increment:.4f}')

        angles = []
        aktueller_winkel = msg.angle_min
        ranges = msg.ranges

        for i in ranges:
            angles.append(aktueller_winkel)
            aktueller_winkel = aktueller_winkel + msg.angle_increment

        angles = np.array(angles)

        rightRanges = []
        rightAngles = []

        for abstand, winkel in zip(ranges, angles):
            if math.isfinite(abstand) and msg.range_min <= abstand <= msg.range_max:
                rightRanges.append(abstand)
                rightAngles.append(winkel)



        ranges = np.array(rightRanges)
        angles = np.array(rightAngles)

        sec_distance = self.get_parameter('sec_distance').value

        maxAngel = math.radians(30.0)
        frontDistance = float('inf')

        for distance, angle in zip(ranges,angles):
            angle_to_front = abs(math.atan2(math.sin(angle), math.cos(angle)))

            if angle_to_front <= maxAngel:
                if distance < frontDistance:
                    frontDistance = distance
        self.to_close_to_wall = frontDistance < sec_distance


    def answ(self,msg):
        msg = TwistStamped()
        msg.header.stamp = self.get_clock().now().to_msg()

        timeout = False
        if self.time_bevor_last_msg is not None:
            elapsed = (self.get_clock().now() - self.time_bevor_last_msg).nanoseconds / 1e9
            timeoutMax = self.get_parameter('timeout').value
            timeout = elapsed > timeoutMax

        if timeout:
            msg.twist.linear.x = 0.0
            msg.twist.angular.z = 0.0
        elif self.to_close_to_wall and self.linear > 0.0:
            msg.twist.linear.x = 0.0
            msg.twist.angular.z = self.angular

        else:
            msg.twist.linear.x = self.linear
            msg.twist.angular.z = self.angular

        self.publisher_.publish(msg)


def main(args=None):
    rclpy.init(args=args)
    node = MotorController()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()

if __name__ == '__main__':

    main()