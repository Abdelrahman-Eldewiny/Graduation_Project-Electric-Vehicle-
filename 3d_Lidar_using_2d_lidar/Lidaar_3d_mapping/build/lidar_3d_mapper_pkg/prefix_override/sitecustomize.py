import sys
if sys.prefix == '/usr':
    sys.real_prefix = sys.prefix
    sys.prefix = sys.exec_prefix = '/home/ae-programmer/Lidaar_everything/install/lidar_3d_mapper_pkg'
