import rclpy
import cv2

from datetime import datetime
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Image, CompressedImage
from cv_bridge import CvBridge


class CameraViewer(Node):
    def __init__(self):

        super().__init__('camera_viewer')

        self.bridge = CvBridge()  # ROS2-Bilder in OpenCV-Bilder umwandeln
        self.latest_image = None  # Zuletzt empfangenes Bild
        self.displayed_image = None  # Aktuell angezeigtes Bild

        # Topic und Bildtyp sind Parameter wie erfordert
        self.declare_parameter('image_topic', '/camera/image_raw')
        self.declare_parameter('image_type', 'Image')
        # Parameter auslesen
        self.image_topic = self.get_parameter('image_topic').value
        self.image_type = self.get_parameter('image_type').value


        # Prueft welcher Datentyp empfangen werden soll 
        if self.image_type == 'Image':
            msg_type = Image
        elif self.image_type == 'CompressedImage':
            msg_type = CompressedImage
        else:
            raise ValueError('Unbekannter Bildtyp')

        self.subscription = self.create_subscription(msg_type,self.image_topic,self.receive_Image,qos_profile_sensor_data)

        # Bild einmal pro sek anzeigen
        self.create_timer(1.0, self.show_image)

        # Tastatureingaben alle 30 Milisek ueberpruefen
        self.create_timer(0.03, self.check_keyboard)

    def receive_Image(self, msg):
        self.latest_image = msg

    def show_image(self):

        if self.latest_image is not None:

            # Bild abhängig vom Bildtyp umwandeln
            if self.image_type == 'Image':
                self.displayed_image = self.bridge.imgmsg_to_cv2(self.latest_image, desired_encoding='bgr8')

            else:
                self.displayed_image = self.bridge.compressed_imgmsg_to_cv2(self.latest_image, desired_encoding='bgr8')

            # Bild anzeigen
            cv2.imshow('Camera Viewer', self.displayed_image)

    def check_keyboard(self):

        if self.displayed_image is not None:
            key = cv2.waitKey(1) & 0xFF

            if key == ord('s'):
                filename = datetime.now().strftime('shot_%Y%m%d_%H%M%S_%f.jpg')

                cv2.imwrite(filename, self.displayed_image)


def main():
    # ROS2 initialisieren
    rclpy.init()

    node = CameraViewer()

    # Node versuchen auszuführen
    try:
        rclpy.spin(node)

    except KeyboardInterrupt:
        pass

    finally:
        cv2.destroyAllWindows()
        node.destroy_node()

        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()