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

        self.declare_parameter('linear_speed', 0.15)
        self.declare_parameter('angular_speed', 1.0)

        self.start_lin = self.get_parameter('linear_speed').value
        self.start_ang = self.get_parameter('angular_speed').value

        self.percent = 100

        self.check_max_speed()
        self.print_speed()

    def current_speed(self):
        factorlin = self.percent / 100
        current_lin = self.start_lin * factorlin

        factorang = self.percent / 100
        current_ang = self.start_ang * factorang

        return current_lin, current_ang

    def print_speed(self):
        lin, ang = self.current_speed()
        print(f'Geschwindigkeit {lin} m/s | Winkelgeschwindigkeit {ang} rad/s')

    def check_max_speed(self):
        lin, ang = self.current_speed()

        while (lin > MAX_LIN or ang > MAX_ANG) and self.percent > 10:
            self.percent -= 10
            lin, ang = self.current_speed()

    def change_speed(self, step):
        self.percent += step

        self.check_max_speed()

        if self.percent < 10:
            self.percent = 10

        self.print_speed()

        self.lin_dir = 0
        self.ang_dir = 0
        self.last_key_time = 0.0

    def move(self, lin_dir, ang_dir):
        self.lin_dir = lin_dir
        self.ang_dir = ang_dir
        self.last_key_time = time.monotonic()

    def stop(self):
        self.lin_dir = 0
        self.ang_dir = 0

    def publish_twist(self):
        if time.monotonic() - self.last_key_time > KEY_TIMEOUT:
            self.stop()

        lin, ang = self.current_speed()

        msg = Twist()
        msg.linear.x = float(self.lin_dir * lin)
        msg.angular.z = float(self.ang_dir * ang)

        self.pub.publish(msg)