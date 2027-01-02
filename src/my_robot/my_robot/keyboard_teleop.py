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

    def print_instructions(self):
        print('Pfeiltasten: fahren | +/-: Tempo | Leertaste: Stopp | q: Ende')

    def handle_key(self):
        fd = sys.stdin.fileno()
        old = termios.tcgetattr(fd)

        try:
            tty.setcbreak(fd)

            while rclpy.ok():
                rclpy.spin_once(self, timeout_sec=0.0)

                if select.select([fd], [], [], 0.05)[0]:
                    data = os.read(fd, 32).decode(errors='ignore')

                    if data.endswith('\x1b[A'):
                        self.move(1, 0)
                    elif data.endswith('\x1b[B'):
                        self.move(-1, 0)
                    elif data.endswith('\x1b[D'):
                        self.move(0, 1)
                    elif data.endswith('\x1b[C'):
                        self.move(0, -1)
                    elif data.endswith(' '):
                        self.stop()
                        self.get_logger().info('Stopp')
                    elif data.endswith('+'):
                        self.change_speed(10)
                    elif data.endswith('-'):
                        self.change_speed(-10)
                    elif data.endswith('q'):
                        break

        finally:
            self.pub.publish(Twist())
            termios.tcsetattr(fd, termios.TCSADRAIN, old)

    self.timer = self.create_timer(0.1, self.publish_twist)

    self.print_instructions()
    self.check_max_speed()
    self.print_speed()

def main(args=None):
    rclpy.init(args=args, signal_handler_options=SignalHandlerOptions.NO)
    node = Keyboard()

    try:
        node.handle_key()
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()

        if rclpy.ok():
            rclpy.shutdown()

if __name__ == '__main__':
    main()