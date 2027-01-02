from glob import glob

from setuptools import find_packages, setup

package_name = 'slam_mapping'

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', glob('launch/*.py')),
        ('share/' + package_name + '/config', glob('config/*.yaml')),
        ('share/' + package_name + '/rviz', glob('rviz/*.rviz')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Talha',
    maintainer_email='talha@example.com',
    description='AP-06 SLAM Kartenerstellung mit slam_toolbox',
    license='MIT',
    entry_points={
        # WIP
    },
)
