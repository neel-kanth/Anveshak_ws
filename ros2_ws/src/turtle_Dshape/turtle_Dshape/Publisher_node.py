import rclpy
from rclpy.node import Node

from geometry_msgs.msg import Twist
from rcl_interfaces.msg import SetParametersResult
from math import pi as pi_value

class MinimalPublisher(Node):
    
    def __init__(self):
        super().__init__('velocity_control_node')
        self.publisher = self.create_publisher(Twist,'/turtle1/cmd_vel',10)
        timer_period = 0.1
        self.timer = self.create_timer(timer_period, self.timer_callback)
        

        self.linear_x = 1.0
        self.radius = 1.0
        self.w = 1.0

        self.angular_z = self.linear_x / self.radius

        self.declare_parameter('theta',0.0)
        self.theta = 0.0

        self.add_on_set_parameters_callback(self.parameter_callback)

        self.state_index = -1
        self.state_start_time = None

        self.i = 0

    def parameter_callback(self, params):
        for param in params:
            if param.name == 'theta':
                self.theta = param.value
                self.get_logger().info('Received new theta: %.2f radians' % self.theta)

                self.state_index = 0
                self.state_start_time = self.get_clock().now()

        return SetParametersResult(successful=True)

    def timer_callback(self):
        msg = Twist()

        if self.state_index == -1:
            msg.linear.x = 0.0
            msg.angular.z = 0.0
            self.publisher.publish(msg)
            return
        
        if self.state_start_time == None:
            self.state_start_time = self.get_clock().now()

        now = self.get_clock().now()
        elapsed_seconds = (now - self.state_start_time).nanoseconds / 1e9

        if self.state_index == 0:
            msg.linear.x = 0.0
            msg.angular.z = self.w if self.theta > 0 else -self.w
        
            if elapsed_seconds > abs(self.theta) / self.w :
                self.state_index = 1
                self.state_start_time = now
                #Getting to that param theta, and then doing whatever.

        elif self.state_index == 1:
            msg.linear.x = self.linear_x
            msg.angular.z = 0.0
            
            if elapsed_seconds > (2* self.radius / self.linear_x):
                self.state_index = 2
                self.state_start_time = now

        elif self.state_index == 2:
            msg.linear.x = 0.0
            msg.angular.z = -self.w

            if elapsed_seconds > (pi_value / (2 * self.w)):
                self.state_index = 3
                self.state_start_time = now

        elif self.state_index == 3:
            msg.linear.x = self.linear_x
            msg.angular.z = -self.angular_z

            if elapsed_seconds > (pi_value * self.radius / self.linear_x):
                self.state_index = 4
                self.state_start_time = now

        elif self.state_index == 4:
            msg.linear.x = 0.0
            msg.angular.z = -self.w
            
            if elapsed_seconds > (pi_value / (2 * self.w)):
                self.state_index = 5
                self.state_start_time = now

        elif self.state_index == 5:
            msg.linear.x = 0.0
            msg.angular.z = -self.w if self.theta > 0 else self.w

            if elapsed_seconds > (abs(self.theta) / self.w):
                self.state_index = 6
                self.state_start_time = now

        elif self.state_index == 6:
            self.get_logger().info('FInished D, waiting for next target')
            msg.linear.x = 0.0
            msg.angular.z = 0.0

        self.publisher.publish(msg)

        self.get_logger().info('Publishing state %d | v: %.2f, w: %.2f' %
                               (self.state_index, msg.linear.x , msg.angular.z))
        self.i += 1

def main(args=None):
    rclpy.init(args=args)

    node = MinimalPublisher()

    rclpy.spin(node)

    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
    