#!/usr/bin/env python3
"""
测试脚本：发布模拟的odom数据
用于测试MQTT桥接是否工作
"""

import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
import time
import math

class TestOdomPublisher(Node):
    def __init__(self):
        super().__init__('test_odom_publisher')
        
        # 创建发布者
        self.publisher = self.create_publisher(Odometry, '/odom', 10)
        
        # 创建定时器
        self.timer = self.create_timer(0.1, self.publish_odom)  # 10Hz
        
        self.x = 0.0
        self.y = 0.0
        self.yaw = 0.0
        self.get_logger().info('测试odom发布器已启动')
    
    def publish_odom(self):
        msg = Odometry()
        
        # 设置header
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = 'odom'
        msg.child_frame_id = 'base_link'
        
        # 模拟位置（圆形运动）
        self.yaw += 0.1  # 每次增加0.1弧度
        self.x = 2.0 * math.cos(self.yaw)
        self.y = 2.0 * math.sin(self.yaw)
        
        # 设置位置
        msg.pose.pose.position.x = self.x
        msg.pose.pose.position.y = self.y
        msg.pose.pose.position.z = 0.0
        
        # 设置方向（四元数）
        from geometry_msgs.msg import Quaternion
        import tf_transformations
        
        q = tf_transformations.quaternion_from_euler(0, 0, self.yaw)
        msg.pose.pose.orientation.x = q[0]
        msg.pose.pose.orientation.y = q[1]
        msg.pose.pose.orientation.z = q[2]
        msg.pose.pose.orientation.w = q[3]
        
        # 设置速度
        msg.twist.twist.linear.x = 0.5
        msg.twist.twist.linear.y = 0.0
        msg.twist.twist.linear.z = 0.0
        msg.twist.twist.angular.x = 0.0
        msg.twist.twist.angular.y = 0.0
        msg.twist.twist.angular.z = 0.2
        
        # 发布消息
        self.publisher.publish(msg)
        
        # 显示信息
        self.get_logger().info(
            f'发布odom: x={self.x:.2f}, y={self.y:.2f}, yaw={self.yaw:.2f}',
            throttle_duration_sec=1.0  # 每秒只显示一次
        )

def main():
    rclpy.init()
    node = TestOdomPublisher()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
