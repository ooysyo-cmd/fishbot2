from setuptools import setup
import os
from glob import glob
package_name = 'odom_mqtt_bridge'
setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        # 如果有配置文件可以添加
        # (os.path.join('share', package_name, 'config'), glob('config/*.yaml')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='ts',
    maintainer_email='ts@example.com',
    description='Bridge fishbot odometry data to MQTT',
    license='Apache License 2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'odom_mqtt_publisher = odom_mqtt_bridge.odom_mqtt_publisher:main',
        ],
    },
)