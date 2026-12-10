import math
import rclpy

from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist, TwistStamped


class MotorController(Node):
    """
    Motorsteuerung mit Sicherheitsfunktionen.

    Eingaenge:
      /cmd_vel_key  (geometry_msgs/Twist)  Fahrbefehle, z. B. von der Tastatur
      /scan         (sensor_msgs/LaserScan) Lidar-Daten

    Ausgang:
      /cmd_vel      (geometry_msgs/TwistStamped oder Twist, per Parameter
                     output_type umschaltbar), gesendet mit 10 Hz

    Sicherheit:
      - Geschwindigkeitsbegrenzung (max_linear, max_angular)
      - Watchdog: kein Befehl innerhalb von cmd_timeout -> Stopp
      - Hindernisstopp: Vorwaertsfahrt gesperrt, wenn vorne (+-front_angle)
        ein Hindernis naeher als stop_distance ist. Drehen und Rueckwaerts-
        fahren bleiben moeglich.
    """

    def __init__(self):
        super().__init__('motor_controller')



        # Parameter
        self.declare_parameter('scan_topic', '/scan')           # Lidar Daten die man bekommt durch den scan
        self.declare_parameter('cmd_in_topic', '/cmd_vel_key')  # Steuerung
        self.declare_parameter('cmd_out_topic', '/cmd_vel')     # Steuerung output
        self.declare_parameter('output_type', 'TwistStamped')   # twist typ (für sim)
        self.declare_parameter('frame_id', 'base_link')         # Header (nur TwistStamped)
        self.declare_parameter('publish_rate', 10.0)            # Wieviel Hz es läuft
        self.declare_parameter('max_linear', 0.20)              # max geschwindikeit
        self.declare_parameter('max_angular', 1.00)             # Max drehung
        self.declare_parameter('cmd_timeout', 0.5)              # watchdog
        self.declare_parameter('stop_distance', 0.35)           # Stopdistanz
        self.declare_parameter('front_angle', 30.0)             # Stopdistanz wirkung auf grad
        self.declare_parameter('scan_timeout', 0.5)             # Wieviel zeit es braucht wenn es keine scans bekommt komplett zu stoppen




        # Zuweisungen
        scan_topic = self.get_parameter('scan_topic').value
        cmd_in_topic = self.get_parameter('cmd_in_topic').value
        cmd_out_topic = self.get_parameter('cmd_out_topic').value
        self.output_type = self.get_parameter('output_type').value
        self.frame_id = self.get_parameter('frame_id').value
        publish_rate = self.get_parameter('publish_rate').value
        self.max_linear = self.get_parameter('max_linear').value
        self.max_angular = self.get_parameter('max_angular').value
        self.cmd_timeout = self.get_parameter('cmd_timeout').value
        self.stop_distance = self.get_parameter('stop_distance').value
        self.front_angle = self.get_parameter('front_angle').value
        self.scan_timeout = self.get_parameter('scan_timeout').value



        # Parameter pruefen
        if self.output_type not in ('Twist', 'TwistStamped'):
            raise ValueError("output_type muss 'Twist' oder 'TwistStamped' sein")
        
        if publish_rate <= 0:
            raise ValueError('publish_rate muss positiv sein')
        
        if self.max_linear <= 0 or self.max_angular <= 0:
            raise ValueError('max_linear und max_angular muessen positiv sein')
        
        if self.cmd_timeout <= 0 or self.scan_timeout <= 0:
            raise ValueError('cmd_timeout und scan_timeout muessen positiv sein')
        
        if self.stop_distance <= 0:
            raise ValueError('stop_distance muss positiv sein')
        
        if not 0 < self.front_angle <= 180:
            raise ValueError('front_angle muss zwischen 0 und 180 Grad liegen')



        # Zustand
        self.front_distance = math.inf   # kleinster Abstand im vorderen Bereich
        self.valid_count = 0             # Anzahl gueltiger Messpunkte im letzten Scan
        self.last_scan_time = None       # Zeitpunkt des letzten Scans
        self.cmd_linear = 0.0            # gewuenschte Vorwaertsgeschwindigkeit
        self.cmd_angular = 0.0           # gewuenschte Drehgeschwindigkeit
        self.last_cmd_time = None        # Zeitpunkt des letzten Befehls



        # Kommunikation
        if self.output_type == 'TwistStamped':
            self.cmd_pub = self.create_publisher(TwistStamped,cmd_out_topic, 10)

        else:
            self.cmd_pub = self.create_publisher(Twist, cmd_out_topic,10)

        self.scan_sub = self.create_subscription(
            LaserScan, 
            scan_topic, 
            self.scan_callback,
            qos_profile_sensor_data


        )

        self.cmd_sub = self.create_subscription(
            Twist,
            cmd_in_topic,
            self.cmd_callback,
            10
        )

        # Mit fester Frequenz senden
        self.timer = self.create_timer(1.0/ publish_rate, self.control_loop)

        self.get_logger().info( f'Motor Controller gestartet: {cmd_in_topic} -> {cmd_out_topic} '  f'({self.output_type},{publish_rate:.1f} Hz)')


        

    # Von den Sacns die Daten auswerten( von Lidar)
    def scan_callback(self, msg):

        front = math.inf 
        valid_count = 0



        for i, distance in enumerate(msg.ranges ):

            # Ungueltige Messwerte ignorieren
            if not math.isfinite( distance): 
                continue 

            # Wenn ncihts getroffen oder fehler sind fann wird es übersprungen
            if not msg.range_min <= distance <= msg.range_max: 
                continue 

            valid_count += 1



            angle_deg = math.degrees(msg.angle_min + i * msg.angle_increment )

            # Winkelberechnung das es nur +-180 geht
            angle_deg = (angle_deg + 180) % 360- 180

            # Das macht die angles positiv und schaut dass es nach vorne schaut
            if abs(angle_deg) <= self.front_angle:
                front= min(front, distance)
            

        self.front_distance= front
        self.valid_count= valid_count
        self.last_scan_time = self.get_clock().now()

    # "Befehle" Nehmen und die abspeichen bzw. Prüfen (zum fahren)
    def cmd_callback(self, msg):

        linear = msg.linear.x
        angular = msg.angular.z

        # Ungueltige Werte ignorieren
        if not math.isfinite(linear) or not math.isfinite(angular):
            return

        # Werte updaten
        self.cmd_linear= linear
        self.cmd_angular = angular
        self.last_cmd_time = self.get_clock().now()

    # Wert auf -limit ... +limit begrenzen

    @staticmethod
    def clamp(value, limit):

        return max(-limit, min(limit, value))


    # Prüfung ob man noch nach vorne fahren kann
    def forward_blocked(self):

        # das ist falls man garkeinen scan bekommt hatte
        if self.last_scan_time is None:
            return True, 'Warte auf Lidar-Daten'



        # Wie lang der vorherige war
        scan_age = (self.get_clock().now() - self.last_scan_time).nanoseconds * 1e-9


        if scan_age > self.scan_timeout:
            return True, 'Lidar-Daten zu alt'


        if self.valid_count == 0:
            return True, 'Keine gueltigen Lidar-Messpunkte'

        if self.front_distance < self.stop_distance:
            return True, f'Hindernis vorne bei {self.front_distance:.2f} m'

        return False,''

    # Wird mit 10 Hz aufgerufen
    def control_loop(self): 

        linear = 0.0
        angular = 0.0



        # Watchdog: Befehl nur verwenden, wenn er aktuell ist
        if self.last_cmd_time is not None:

            # Wie der scan der age
            cmd_age = (self.get_clock().now() - self.last_cmd_time).nanoseconds * 1e-9


            if cmd_age <= self.cmd_timeout: 
                linear= self.cmd_linear
                angular = self.cmd_angular
            else:
                self.get_logger( ).warn('Kein aktueller Befehl, Roboter gestoppt (Watchdog)', throttle_duration_sec=2.0 )

        # Geschwindigkeiten begrenzen
        linear = self.clamp(linear, self.max_linear)
        angular = self.clamp(angular, self.max_angular) 
 
        # Dass man halt nicht gegen die Wnad fahren kann
        if linear > 0.0: 

            blocked, reason =self.forward_blocked()
 
            if blocked: 
                linear= 0.0
                self.get_logger().warn( f'Vorwaerts gesperrt:{reason}',throttle_duration_sec=2.0 )

        self.publish_cmd(linear,angular) 

    # Im cmd alles ausgeebn 
    def publish_cmd(self, linear, angular): 

        if self.output_type == 'TwistStamped':
            msg = TwistStamped()
            msg.header.stamp = self.get_clock().now().to_msg()
            msg.header.frame_id = self.frame_id
            msg.twist.linear.x = float(linear)
            msg.twist.angular.z = float(angular)

        else:
            msg = Twist() 
            msg.linear.x= float(linear)
            msg.angular.z= float(angular)
        self.cmd_pub.publish( msg)



# Mainloop
def main(args=None):

    rclpy.init(args=args)
    node = None

    try:
        node = MotorController()
        rclpy.spin(node)


    except KeyboardInterrupt:
        pass


    finally:

        if node is not None:
            # Beim Beenden den Roboter anhalten

            try:
                node.publish_cmd(0.0,0.0 )
            except Exception:

                pass

            node.destroy_node()


        if rclpy.ok( ):
            rclpy.shutdown( )


if __name__ == '__main__':

    main()