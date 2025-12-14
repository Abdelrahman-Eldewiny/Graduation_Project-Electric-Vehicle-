from setuptools import find_packages, setup

package_name = 'vision_nodes'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=[
        'setuptools',
        'opencv-python',
        'ultralytics',
        'pyttsx3',
        'mediapipe',
        'numpy',
    ],
    zip_safe=True,
    maintainer='ae-programmer',
    maintainer_email='ae-programmer@todo.todo',
    description='Vision nodes for traffic sign recognition and face/eye detection',
    license='Apache License 2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
           'traffic_sign_node = vision_nodes.traffic_sign_node:main',
           'face_detection_node = vision_nodes.face_detection_node:main',
           'gui_node = vision_nodes.smart_gui_node:main',
        ],
    },
)

