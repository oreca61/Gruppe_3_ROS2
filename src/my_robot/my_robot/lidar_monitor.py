import math
import rclpy

from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import LaserScan
from nav_msgs.msg import Odometry


class LidarMonitor(Node):

    def __init__(self):
        super().__init__('lidar_monitor')

        self.scan_data = None # Zuletzt empfangene Lidar-Messwerte
        self.last_position = None # Vorherige Position des Roboters
        self.total_distance = 0.0 # Insgesamt gefahrene Strecke

        self.declare_parameter('scan_topic', '/scan') # Woher die Lidar Datei kommt
        self.declare_parameter('odom_topic', '/odom') # Woher die Positionsdaten kommen
        self.declare_parameter('update_rate', 5.0) # Wie oft die Anzeige pro Sek. aktulisiert wird

        # Zuvor Definierte Parameter auslesen und als lokale Variablen speichern
        scan_topic = self.get_parameter('scan_topic').value
        odom_topic = self.get_parameter('odom_topic').value
        update_rate = self.get_parameter('update_rate').value

        # Ueberprufen ob die aktulisierung gueltig ist, sie darf nicht kleiner als 0 sein
        if update_rate <= 0:
            raise ValueError('update_rate muss positiv sein')

        # Lidar-Daten empfangen
        self.scan_sub = self.create_subscription(
            LaserScan,
            scan_topic,
            self.scan_callback,
            qos_profile_sensor_data
        )

        # Positionsdaten empfangen
        self.odom_sub = self.create_subscription(
            Odometry,
            odom_topic,
            self.odom_callback,
            qos_profile_sensor_data
        )

        # Terminal regelmaessig aktualisieren
        self.timer = self.create_timer(
            1.0 / update_rate,
            self.display_data
        )

        self.get_logger().info('Lidar Monitor gestartet')

    # Lidar Daten empfangen
    def scan_callback(self, msg):
        self.scan_data = msg

    # gefahrene Strecke berechnen
    def odom_callback(self, msg):

        x = msg.pose.pose.position.x
        y = msg.pose.pose.position.y

        if not math.isfinite(x) or not math.isfinite(y):
            return

        if self.last_position is not None:

            old_x, old_y = self.last_position

            distance = math.hypot(
                x - old_x,
                y - old_y
            )

            self.total_distance += distance

        self.last_position = (x, y)

    # Ausgabe in einem Format sauber ausgeben
    def format_distance(self, distance):

        if math.isinf(distance):
            return 'Keine Messung'

        return f'{distance:.2f} m'

    def display_data(self):

        # Terminal leeren
        print('\033[2J\033[H', end='')

        print('========== LIDAR MONITOR ==========')

        if self.scan_data is None:
            print('Warte auf Lidar-Daten ...', flush=True)
            return

        scan = self.scan_data

        valid_points = []

        sectors = {
            'Vorne': math.inf,
            'Links': math.inf,
            'Hinten': math.inf,
            'Rechts': math.inf
        }

        for i, distance in enumerate(scan.ranges):

            # Ungueltige Messwerte ignorieren
            if not math.isfinite(distance):
                continue

            if not scan.range_min <= distance <= scan.range_max:
                continue

            angle = scan.angle_min + i * scan.angle_increment

            angle_deg = math.degrees(angle)

            # Winkel auf -180 bis +180 Grad bringen
            angle_deg = (angle_deg + 180) % 360 - 180

            valid_points.append((distance, angle_deg))

            if -45 <= angle_deg < 45:
                sector = 'Vorne'

            elif 45 <= angle_deg < 135:
                sector = 'Links'

            elif -135 <= angle_deg < -45:
                sector = 'Rechts'

            else:
                sector = 'Hinten'

            sectors[sector] = min(
                sectors[sector],
                distance
            )

        print(f'Gueltige Messpunkte: {len(valid_points)}'
              f' / {len(scan.ranges)}')

        if valid_points:

            nearest = min(
                valid_points,
                key=lambda point: point[0]
            )

            print(f'Naechstes Objekt: {nearest[0]:.2f} m')
            print(f'Winkel: {nearest[1]:.1f} Grad')

        else:
            print('Keine gueltigen Messpunkte')

        print('\nAbstaende:')

        for direction, distance in sectors.items():

            print(
                f'{direction}: '
                f'{self.format_distance(distance)}'
            )

        if self.last_position is None:
            print('\nWarte auf Odometrie-Daten ...', flush=True)
        else:
            print(f'\nGefahrene Strecke: '
                  f'{self.total_distance:.2f} m', flush=True)


def main(args=None):

    rclpy.init(args=args)
    node = None

    try:
        node = LidarMonitor()
        rclpy.spin(node)

    except KeyboardInterrupt:
        pass

    finally:
        if node is not None:
            node.destroy_node()

        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
