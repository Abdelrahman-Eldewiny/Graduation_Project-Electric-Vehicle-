from setuptools import find_packages, setup

package_name = 'lidar_3d_mapper_pkg'

setup(
    name=package_name,
    version='0.0.0',
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],  # ✅ Only once
    packages=['lidar_3d_mapper_pkg'],
    zip_safe=True,
    maintainer='ae-programmer',
    maintainer_email='ae-programmer@todo.todo',
    description='TODO: Package description',
    license='TODO: License declaration',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'lidar_3d_mapper = lidar_3d_mapper_pkg.lidar_3d_mapper:main',
        ],
    },
)
