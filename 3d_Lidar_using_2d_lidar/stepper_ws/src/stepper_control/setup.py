from setuptools import find_packages, setup

package_name = 'stepper_control'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='nourhan',
    maintainer_email='nourhan@todo.todo',
    description='TODO: Package description',
    license='TODO: License declaration',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            "stepper1 = stepper_control.stepper1:main",
            "stepper_pub = stepper_control.stepper_pub:main",
            "Two_Stepper_Control = stepper_control.Two_Stepper_Control:main"
        ],
    },
)
