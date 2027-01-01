import os, select, sys, termios, time, tty

import rclpy
from rclpy.node import Node
from rclpy.signals import SignalHandlerOptions
from geometry_msgs.msg import Twist

MAX_LIN = 0.22
MAX_ANG = 2.84
KEY_TIMEOUT = 0.6


class Keyboard(Node):
    def __init__(self):
        super().__init__('keyboard_teleop')

        self.pub = self.create_publisher(Twist, '/cmd_vel_key', 10)