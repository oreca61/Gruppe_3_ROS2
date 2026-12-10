import math
import rclpy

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
        # TODO: KENAN 



    # TODO: Parameter pruefen
    # TODO: subsription
    # TODO: Von den Sacns die Daten auswerten( von Lidar) erst nachdem Kenan Fertig ist
    # TODO: Prüfung ob man noch nach vorne fahren kann
    # TODO: vorwärtz blocken
    # TODO: Geschwindigkeit d.h. linear, angular
    # TODO: Hinderniss stop erkennen




# Mainloop
def main(args=None):

if __name__ == '__main__':

    main()