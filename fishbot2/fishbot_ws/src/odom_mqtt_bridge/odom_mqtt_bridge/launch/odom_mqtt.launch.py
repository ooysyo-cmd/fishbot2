from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='odom_mqtt_bridge',
            executable='odom_mqtt_publisher',
            name='odom_mqtt_publisher',
            output='screen',
            parameters=[{
                # 可以通过参数覆盖默认配置
                'mqtt_broker': '172.16.110.128',
                'mqtt_port': 1883,
                'odom_topic': '/odom',
                'publish_rate': 10.0
            }]
        ),
    ])
