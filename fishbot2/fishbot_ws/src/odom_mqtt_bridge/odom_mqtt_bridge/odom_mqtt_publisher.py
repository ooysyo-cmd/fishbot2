import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
import json
import paho.mqtt.client as mqtt
import time
import math
import threading
from rclpy.qos import QoSProfile, QoSHistoryPolicy, QoSReliabilityPolicy
class OdomMqttPublisher(Node):
    def __init__(self):
        super().__init__('odom_mqtt_publisher')        
        # ========== 配置部分 ==========
        # MQTT配置 - 使用你的IP
        self.mqtt_broker = "172.16.110.128"  # 你的IP地址
        self.mqtt_port = 1883                # MQTT默认端口
        self.mqtt_topic = "fishbot/odom"     # MQTT主题        
        # ROS2话题配置 - 根据你的fishbot实际话题修改
        # 先尝试默认话题，如果收不到数据再修改
        self.odom_topic = "/odom"  # fishbot的odom话题        
        # 发布频率限制（Hz）
        self.publish_rate = 10  # 每秒最多发布10次        
        # ========== 初始化 ==========
        self.last_publish_time = 0
        self.mqtt_connected = False        
        # 初始化MQTT客户端
        self.init_mqtt()        
        # 订阅ROS2 odom话题
        self.subscription = self.create_subscription(
            Odometry,    
            self.odom_topic,    
            self.odom_callback,
            QoSProfile(        
                depth=10,  # 队列深度        
                reliability=QoSReliabilityPolicy.BEST_EFFORT,  # 或 RELIABLE        
                history=QoSHistoryPolicy.KEEP_LAST
            ))     
        # 创建定时器检查连接
        self.timer = self.create_timer(5.0, self.check_connection)        
        self.get_logger().info('=' * 50)
        self.get_logger().info('Fishbot Odom MQTT Publisher 启动成功！')
        self.get_logger().info(f'ROS2话题: {self.odom_topic}')
        self.get_logger().info(f'MQTT服务器: {self.mqtt_broker}:{self.mqtt_port}')
        self.get_logger().info(f'MQTT主题: {self.mqtt_topic}')
        self.get_logger().info('=' * 50)    
    def init_mqtt(self):
        """初始化MQTT连接"""
        try:
            self.mqtt_client = mqtt.Client()            
            # 设置回调函数
            self.mqtt_client.on_connect = self.on_mqtt_connect
            self.mqtt_client.on_disconnect = self.on_mqtt_disconnect            
            # 连接MQTT服务器
            self.mqtt_client.connect(self.mqtt_broker, self.mqtt_port, 60)
            self.mqtt_client.loop_start()            
            self.get_logger().info(f'正在连接MQTT服务器 {self.mqtt_broker}:{self.mqtt_port}...')            
        except Exception as e:
            self.get_logger().error(f'MQTT连接失败: {str(e)}')
            self.get_logger().warning('将在后台尝试重新连接...')    
    def on_mqtt_connect(self, client, userdata, flags, rc):
        """MQTT连接成功回调"""
        if rc == 0:
            self.mqtt_connected = True
            self.get_logger().info('✅ MQTT连接成功！')
        else:
            self.mqtt_connected = False
            self.get_logger().error(f'MQTT连接失败，错误码: {rc}')    
    def on_mqtt_disconnect(self, client, userdata, rc):
        """MQTT断开连接回调"""
        self.mqtt_connected = False
        self.get_logger().warning('MQTT连接断开，正在尝试重连...')    
    def check_connection(self):
        """定时检查连接状态"""
        if not self.mqtt_connected:
            self.get_logger().warning('MQTT未连接，尝试重新连接...')
            try:
                self.mqtt_client.reconnect()
            except:
                pass    
    def quaternion_to_yaw(self, x, y, z, w):
        """四元数转偏航角（弧度）"""
        # 避免除以零
        if abs(w) < 1e-7 and abs(z) < 1e-7:
            return 0.0        
        t3 = 2.0 * (w * z + x * y)
        t4 = 1.0 - 2.0 * (y * y + z * z)
        yaw = math.atan2(t3, t4)
        return yaw    
    def odom_callback(self, msg):
        """处理odom消息并发布到MQTT"""
        try:
            # 频率限制
            current_time = time.time()
            if current_time - self.last_publish_time < 1.0 / self.publish_rate:
                return            
            # 检查MQTT连接
            if not self.mqtt_connected:
                self.get_logger().debug('MQTT未连接，跳过发布')
                return            
            # 提取关键数据（简化格式，节省带宽）
            odom_data = {
                'timestamp': current_time,
                'seq': msg.header.stamp.sec,  # 消息序列号
                'position': {
                    'x': float(msg.pose.pose.position.x),
                    'y': float(msg.pose.pose.position.y),
                    'z': float(msg.pose.pose.position.z)
                },
                'orientation': {
                    'yaw': float(self.quaternion_to_yaw(
                        msg.pose.pose.orientation.x,
                        msg.pose.pose.orientation.y,
                        msg.pose.pose.orientation.z,
                        msg.pose.pose.orientation.w
                    ))
                },
                'velocity': {
                    'linear': {
                        'x': float(msg.twist.twist.linear.x),
                        'y': float(msg.twist.twist.linear.y),
                        'z': float(msg.twist.twist.linear.z)
                    },
                    'angular': {
                        'z': float(msg.twist.twist.angular.z)
                    }
                },
                'frame': {
                    'parent': str(msg.header.frame_id),
                    'child': str(msg.child_frame_id)
                }
            }            
            # 转换为JSON字符串
            json_data = json.dumps(odom_data, separators=(',', ':'))            
            # 发布到MQTT
            result = self.mqtt_client.publish(self.mqtt_topic, json_data, qos=1)            
            # 更新最后发布时间
            self.last_publish_time = current_time            
            # 调试信息（每10条显示一次）
            if msg.header.stamp.sec % 10 == 0:
                self.get_logger().debug(
                    f'发布odom数据: '
                    f'x={odom_data["position"]["x"]:.3f}, '
                    f'y={odom_data["position"]["y"]:.3f}, '
                    f'yaw={odom_data["orientation"]["yaw"]:.3f}rad'
                )            
        except Exception as e:
            self.get_logger().error(f'处理odom消息时出错: {str(e)}')    
    def destroy_node(self):
        """清理资源"""
        self.get_logger().info('正在关闭节点...')
        try:
            self.mqtt_client.loop_stop()
            self.mqtt_client.disconnect()
        except:
            pass
        super().destroy_node()
def main(args=None):
    rclpy.init(args=args)    
    try:
        node = OdomMqttPublisher()
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info('接收到Ctrl+C，正在关闭...')
    except Exception as e:
        node.get_logger().error(f'节点运行出错: {str(e)}')
    finally:
        if 'node' in locals():
            node.destroy_node()
        rclpy.shutdown()
if __name__ == '__main__':
    main()