import os
from glob import glob
from setuptools import find_packages, setup

package_name = 'sensor_launch'

# Protected sources live in <repo>/release (Cython-compiled to .so for public release).
# Generate an env hook that puts that directory on PYTHONPATH at `source install/setup.bash`,
# so new files dropped into release/ are importable without listing them anywhere.
here = os.path.dirname(os.path.realpath(__file__))
release_dir = os.path.realpath(os.path.join(here, '..', '..', 'release'))
release_hook = os.path.join(here, 'hook', 'release_path.dsv')
os.makedirs(os.path.dirname(release_hook), exist_ok=True)
with open(release_hook, 'w') as f:
    f.write('prepend-non-duplicate-if-exists;PYTHONPATH;' + release_dir + '\n')

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    package_data={
        package_name: ['*.so'],
    },
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', glob('launch/*.launch.py')),
        ('share/' + package_name + '/config', glob('config/*')),
        ('share/' + package_name + '/environment', [os.path.relpath(release_hook)])
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='mic-732',
    maintainer_email='mic-732@todo.todo',
    description='TODO: Package description',
    license='TODO: License declaration',
    entry_points={
        'console_scripts': [
            'camera = sensor_launch.camera:main',
            'camera_v4l2 = sensor_launch.camera_v4l2:main',
            'camera_resize = sensor_launch.camera_resize:main',
            'image_resize = sensor_launch.image_resize:main',
            'pointcloud_downsample = sensor_launch.pointcloud_downsample:main',
            'sgx_yuv_gmsl_port_resolver = sensor_launch.sgx_yuv_gmsl_port_resolver:main'
        ],
    },
)
