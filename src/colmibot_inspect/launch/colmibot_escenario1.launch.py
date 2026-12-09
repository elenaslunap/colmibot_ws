import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition, UnlessCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PythonExpression
from launch_ros.actions import Node


def generate_launch_description():
    pkg_desc = get_package_share_directory('robot_description')
    mundo = os.path.join(pkg_desc, 'launch', 'gazebo_escenario1.launch.py')
    # Robot sin mallas para la VM de Parallels (igual que en escenarioLab): con
    # render por software las mallas del robot completo salen en la camara y en
    # los ToF, que ven un "obstaculo" permanente enfrente
    mundo_simple = os.path.join(pkg_desc, 'launch', 'gazebo_simple.launch.py')
    robot_simple = LaunchConfiguration('robot_simple')
    aruco = os.path.join(pkg_desc, 'launch', 'aruco.launch.py')

    ruta = LaunchConfiguration('ruta')
    obstaculos = LaunchConfiguration('obstaculos')
    inspeccion = LaunchConfiguration('inspeccion')
    panel = LaunchConfiguration('panel')
    sim = {'use_sim_time': True}

    ver_cajas = IfCondition(PythonExpression([
        "'", inspeccion, "' == 'true' and '", LaunchConfiguration('ver_cajas'), "' == 'true'"
    ]))

    return LaunchDescription([
        DeclareLaunchArgument('ruta', default_value='true',
                              description='Lanza ruta_escenario1 hacia /cmd_vel_auto'),
        DeclareLaunchArgument('obstaculos', default_value='true',
                              description='Activa las cajas rojas dinamicas por posicion'),
        DeclareLaunchArgument('inspeccion', default_value='true',
                              description='Activa aruco_opencv + alinear_aruco en los 3 puntos'),
        DeclareLaunchArgument('ver_cajas', default_value='true',
                              description='Abre ventana de box_detector al tomar cada foto'),
        DeclareLaunchArgument('panel', default_value='true',
                              description='Abre el panel de inspeccion Tkinter'),
        DeclareLaunchArgument('robot_simple', default_value='false',
                              description='true: robot sin mallas (gazebo_simple, para la VM de Parallels)'),

        # 1. Ambiente (incluye obstaculos_escenario1.py en robot_description)
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(mundo),
            launch_arguments={'control': 'false', 'obstaculos': obstaculos}.items(),
            condition=UnlessCondition(robot_simple),
        ),
        # Con robot_simple: mismo mundo y pose inicial (6.5, 4.5, -90 grados) y las
        # mismas cajas rojas dinamicas, que no dependen del modelo del robot
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(mundo_simple),
            launch_arguments={'mundo': 'escenario1', 'control': 'false'}.items(),
            condition=IfCondition(robot_simple),
        ),
        Node(package='robot_description', executable='obstaculos_escenario1.py',
             output='screen', parameters=[sim],
             condition=IfCondition(PythonExpression([
                 "'", robot_simple, "' == 'true' and '", obstaculos, "' == 'true'"]))),

        # 2. Componentes
        Node(package='colmibot_inspect', executable='tof_to_range',
             output='screen', parameters=[sim]),
        Node(package='joy', executable='joy_node', output='screen'),
        Node(package='colmibotbasics', executable='colmibot_controller',
             output='screen', remappings=[('/cmd_vel', '/cmd_vel_teleop')]),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(aruco),
            condition=IfCondition(inspeccion)),
        Node(package='colmibotbasics', executable='box_detector',
             output='screen',
             parameters=[{'image_topic': '/inspeccion/foto', 'log_all': True}],
             condition=ver_cajas),

        # 3. Orquestadores
        Node(package='colmibot_inspect', executable='mode_manager',
             output='screen', parameters=[sim]),
        Node(package='colmibotbasics', executable='ruta_escenario1',
             output='screen',
             parameters=[{'inspeccion_aruco': inspeccion}],
             remappings=[('/cmd_vel', '/cmd_vel_auto')],
             condition=IfCondition(ruta)),
        Node(package='colmibotbasics', executable='alinear_aruco',
             output='screen',
             parameters=[sim, {'marker_ids': [0, 1, 2],
                               'auto_start': False,
                               'cmd_vel_topic': '/cmd_vel_auto',
                               'target_distance': 0.90,
                               'tol_position': 0.07,
                               'tol_angle_deg': 6.0,
                               'foto_en_fallo': True}],
             condition=IfCondition(inspeccion)),

        # Panel de operador: 3 puntos de control (ArUco 0, 1 y 2)
        Node(package='colmibotbasics', executable='panel_inspeccion',
             output='screen',
             parameters=[{'puntos': [0, 1, 2]}],
             condition=IfCondition(panel)),

        # 4. Seguridad
        Node(package='colmibot_inspect', executable='safety_stop',
             output='screen', parameters=[sim]),
    ])