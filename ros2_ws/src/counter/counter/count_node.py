import rclpy
from rclpy.node import Node

from std_msgs.msg import Int8


class MinimalSubscriber(Node):

    def __init__(self):
        super().__init__('minimal_subscriber')
        self.subscription = self.create_subscription(Int8
                                                     ,'/number'
                                                     , self.listener_callback
                                                     ,10)
        self.subscription

        self.publisher = self.create_publisher(Int8,'/count',10)

        self.counter = 0
        self.current_Number = None
    
    def listener_callback(self,msg):
        if self.current_Number != msg.data:
            self.current_Number = msg.data
            self.counter = 0

        self.counter += 1

        self.get_logger().info(f'Received Number: {msg.data} | Counter: {self.counter}')

        count_msg = Int8()
        count_msg.data = self.counter        #type conversion type shit
        self.publisher.publish(count_msg)

def main(args=None):
    rclpy.init(args=args)

    minimal_subscriber = MinimalSubscriber()

    rclpy.spin(minimal_subscriber)

    #Destroy the node explicitly
    minimal_subscriber.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()