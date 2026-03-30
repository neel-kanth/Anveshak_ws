import rclpy
from rclpy.node import Node

from std_msgs.msg import Int8

class MinimalPublisher(Node):

    def __init__(self):
        super().__init__('minimal_publisher')
        self.publisher = self.create_publisher(Int8, '/number', 10)
        self.subscription = self.create_subscription(Int8,'/count',self.listener_callback,10)
        self.subscription
        timer_period = 0.5
        self.timer = self.create_timer(timer_period, self.timer_callback)
        self.n = 0

    def timer_callback(self):
        self.n += 1

        msg = Int8()
        msg.data = self.n
        self.publisher.publish(msg)
        self.get_logger().info('Publishing: "%s" ' % msg.data)

        #Cancel timer so it only fires once at startup
        self.timer.cancel()

    def listener_callback(self,msg):
        count = msg.data

        if count == self.n:
            self.n += 1

        self.get_logger().info(f"Received Count : {count} | Publishing : {self.n}")

        number_msg = Int8()
        number_msg.data = self.n
        self.publisher.publish(number_msg)
        

def main(args=None):
    rclpy.init(args=args)

    minimal_publisher = MinimalPublisher()

    rclpy.spin(minimal_publisher)

    #Destroy the node explicitly.
    minimal_publisher.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()