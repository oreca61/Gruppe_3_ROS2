import rclpy
from nav_msgs.msg import OccupancyGrid

class SLAM(Node):
    def __init__(self):
        super().__init__('SLAM')
        self.declare_parameter("save_interval_sec", 30.0)
        interval = float(self.get_parameter("save_interval_sec").value)

        self.last_map = None
        self.last_state = None
        
        self.map = self.subscription(OccupancyGrid,"/map",self.on_map,10,)
        self.timer = self.create_timer(interval, self.save)


    def map_save(self, msg: OccupancyGrid): # Lamda hat nciht funktioniert
        self.latest_map = msg

    def save(self):
        if self.latest_map is None:
            return

        info = self.last_map
        current_state = (info.width,info.height,info.resolution,list(self.last_map.data),)

        if current_state == self.last_uploaded_state:
            return

        self.last_uploaded_state = current_state


    def main(args=None):
        rclpy.init(args=args)
        node = SLAM()
        try:
            rclpy.spin(node)
        except KeyboardInterrupt:
            pass
        finally:
            node.destroy_node()
            if rclpy.ok():
                rclpy.shutdown()