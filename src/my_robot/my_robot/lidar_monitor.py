import rclpy
import math

from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import LaserScan
from nav_msgs.msg import Odometry
import os


class LidarMonitor(Node):

    def __init__(self):
        super().__init__('lidar_monitor')

        # Empfängt die Lidar Daten 
        self.scan_sub = self.create_subscription(LaserScan, '/scan', self.scan_callback, qos_profile_sensor_data)

        # Positionsdaten empfangen
        self.odom_sub = self.create_subscription(Odometry, '/odom', self.odom_callback, 10)

        self.last_position = None  # Vorherige Position, am Anfang unbekannt
        self.distance = 0.0 # Insgesamt gefahrene Strecke in Metern

    def scan_callback(self, msg):
        # Bei jedem neuen Antrag werden die leeren listen erstellen 
        valid_points = []
        front = []
        left = []
        back = []
        right = []

        # Alle Lidar-Messungen durchgehen
        for i in range(len(msg.ranges)):
            distance = msg.ranges[i]

            # Berechnet den Winkel des aktuellen Messpunktes 
            angle = msg.angle_min + i * msg.angle_increment
            # Wandelt den Winkel von Radiant in Grad um.
            angle = math.degrees(angle)
            
            # Bringt den Winkel im Bereich von -180 und 180
            angle = (angle + 180) % 360 - 180

            #  Uebersprint unnätige Messwerte 
            if not math.isfinite(distance):
                continue

            # Uebersprint die Messerte die ausserhalb des Zahlenbereichs liegen 
            if not msg.range_min <= distance <= msg.range_max:
                continue

            # Gültige Messpunkte mit Winkel speichern
            valid_points.append((distance, angle))

            # Messpunkte den Richtungen zuordnen
            if -45 <= angle < 45:
                front.append(distance)

            elif 45 <= angle < 135:
                left.append(distance)

            elif -135 <= angle < -45:
                right.append(distance)

            else:
                back.append(distance)

        # Terminal leeren um die Daten zu aktulisieren 
        os.system("clear")

        # Nur die gültigen Messpunkte werden ausgegeben 
        print("Gültige Messpunkte:", len(valid_points))

        
        if valid_points:
            distance, angle = min(valid_points) # Sucht den Messpunkt mit der kleinsten Entfernung
            print("Nächstes Objekt:", round(distance, 2), "m")
            print("Winkel:", round(angle, 1), "°")
        else:
            print("Kein gültiger Messpunkt")

        # Kleinsten Abstand pro Richtung ausgeben
        print("Vorne:", self.format_distance(front))
        print("Links:", self.format_distance(left))
        print("Hinten:", self.format_distance(back))
        print("Rechts:", self.format_distance(right))

        # Gefahrene Strecke ausgeben
        print("Gefahren:", round(self.distance, 2), "m")
    
    # Funktion zur Berechnung des kleinsten Abstands 
    def format_distance(self, distances):

        
        if distances:
            return str(round(min(distances), 2)) + " m"

        else:
            return "Keine Messung"

    # die gefahrene Strecke ausrechnen 
    def odom_callback(self, msg):

        # Aktuelle Position des Robotss
        x = msg.pose.pose.position.x
        y = msg.pose.pose.position.y

        # Gefahrene Strecke seit der letzten Messung berechnen
        if self.last_position is not None:
            # Berechnt den Unterschied zur vorgerigen Position des Roboters
            dx = x - self.last_position[0]
            dy = y - self.last_position[1]

            # Berechnt die Entfernung zwischen der alten und neuen Positon 
            self.distance += math.hypot(dx, dy)

        # Aktuelle Position speichern
        self.last_position = (x, y)


def main(args=None):
    # Haptfunktion des Programmes starten 
    rclpy.init(args=args)

    node = LidarMonitor()

    # Hält den node am laufen 
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()