"""Sistema completo de COLMIBOT en escenarioLab.

Capas (ver docs/img/arquitectura_modo_dual.png):
  1. Ambiente      -> robot_description/gazebo_escenarioLab.launch.py
                      (Gazebo, robot, puente, obstaculos); con robot_simple:=true,
                      gazebo_simple.launch.py mundo:=escenarioLab (VM) + los mismos
                      obstaculos (persona fija o que cruza, y caja de regreso)
  2. Componentes   -> tof_to_range, control PS (joy_node + colmibot_controller: mover
                      solo mientras se mantiene X; sirve en MANUAL),
                      aruco_opencv y box_detector (si inspeccion:=true)
  3. Orquestadores -> mode_manager (AUTO/MANUAL), si ruta:=true ruta_escenarioLab y,
                      si inspeccion:=true, alinear_aruco (la ruta lo llama en cada
                      punto de control: alinear, retroceder, foto, regresar)
  4. Seguridad     -> safety_stop (unico publicador de /cmd_vel)

Uso:
  ros2 launch colmibot_inspect colmibot_escenarioLab.launch.py                 # sin ruta (manejo manual)
  ros2 launch colmibot_inspect colmibot_escenarioLab.launch.py ruta:=true      # con la ruta automatica
  ros2 launch colmibot_inspect colmibot_escenarioLab.launch.py obstaculos:=false
  ros2 launch colmibot_inspect colmibot_escenarioLab.launch.py ruta:=true persona_fija:=false
  ros2 launch colmibot_inspect colmibot_escenarioLab.launch.py ruta:=true inspeccion:=false  # TAREA de 3 s, como antes
  ros2 launch colmibot_inspect colmibot_escenarioLab.launch.py ruta:=true robot_simple:=true # VM de Parallels

Quitar obstaculos (simula al operador):
  ros2 run ros_gz_sim remove --ros-args -p world_name:=escenarioLab -p entity_name:=persona_fija
  ros2 run ros_gz_sim remove --ros-args -p world_name:=escenarioLab -p entity_name:=obstaculo_regreso

El teclado no puede ir aqui (necesita su propia terminal):
  ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args \
      -p speed:=0.1 -p turn:=0.5 -r cmd_vel:=/cmd_vel_teleop
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (DeclareLaunchArgument, ExecuteProcess, IncludeLaunchDescription,
                            TimerAction)
from launch.conditions import IfCondition, UnlessCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PythonExpression
from launch_ros.actions import Node


def generate_launch_description():
    pkg_desc = get_package_share_directory('robot_description')
    launch_dir = os.path.join(pkg_desc, 'launch')
    persona_fija_sdf = os.path.join(pkg_desc, 'worlds', 'persona_fija.sdf')
    obstaculo_sdf = os.path.join(pkg_desc, 'worlds', 'obstaculo_regreso.sdf')
    persona_sdf = os.path.join(pkg_desc, 'worlds', 'persona_geometrica.sdf')
    mundo = os.path.join(launch_dir, 'gazebo_escenarioLab.launch.py')
    mundo_simple = os.path.join(launch_dir, 'gazebo_simple.launch.py')
    aruco = os.path.join(launch_dir, 'aruco.launch.py')

    obstaculos = LaunchConfiguration('obstaculos')
    ruta = LaunchConfiguration('ruta')
    persona_fija = LaunchConfiguration('persona_fija')
    inspeccion = LaunchConfiguration('inspeccion')
    robot_simple = LaunchConfiguration('robot_simple')
    sim = {'use_sim_time': True}
    # Obstaculos con el robot simple (los mismos que gazebo_escenarioLab.launch.py)
    simple_caja_tiempo = IfCondition(PythonExpression([
        "'", robot_simple, "' == 'true' and '", obstaculos, "' == 'true' and '",
        ruta, "' != 'true'"]))
    caja_al_regreso = IfCondition(PythonExpression([
        "'", obstaculos, "' == 'true' and '", ruta, "' == 'true'"]))
    simple_persona = IfCondition(PythonExpression([
        "'", robot_simple, "' == 'true' and '", obstaculos, "' == 'true' and '",
        persona_fija, "' == 'true'"]))
    simple_persona_cruza = IfCondition(PythonExpression([
        "'", robot_simple, "' == 'true' and '", obstaculos, "' == 'true' and '",
        persona_fija, "' == 'false'"]))

    def mover_persona(vel_y):
        return ExecuteProcess(
            cmd=['gz', 'topic', '-t', '/model/persona_geometrica/cmd_vel',
                 '-m', 'gz.msgs.Twist', '-p', f'linear: {{y: {vel_y}}}'],
            output='screen')

    ver_cajas = IfCondition(PythonExpression([
        "'", inspeccion, "' == 'true' and '", LaunchConfiguration('ver_cajas'), "' == 'true'"]))

    return LaunchDescription([
        DeclareLaunchArgument(
            'obstaculos', default_value='true',
            description='Persona y caja de regreso (true/false)'),
        DeclareLaunchArgument(
            'persona_fija', default_value='true',
            description='Persona quieta sobre la ruta (true) o que cruza con timers (false)'),
        DeclareLaunchArgument(
            'ruta', default_value='false',
            description='Lanza ruta_escenarioLab hacia /cmd_vel_auto (true/false)'),
        DeclareLaunchArgument(
            'inspeccion', default_value='true',
            description='Inspeccion con ArUco en los puntos de control: aruco_opencv + '
                        'alinear_aruco, y la ruta les cede el control (true/false)'),
        DeclareLaunchArgument(
            'ver_cajas', default_value='true',
            description='Ventanas de box_detector con cada foto de inspeccion (true/false)'),
        DeclareLaunchArgument(
            'panel', default_value='true',
            description='Panel de operador: modo, botones AUTO/MANUAL/paro y cuenta de cajas'),
        DeclareLaunchArgument(
            'robot_simple', default_value='false',
            description='true: robot sin mallas (gazebo_simple, para la VM de Parallels), '
                        'con los mismos obstaculos'),

        # 1. Ambiente
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(mundo),
            launch_arguments={'obstaculos': obstaculos,
                              'persona_fija': persona_fija,
                              # Con ruta, la caja la crea caja_regreso_lab al regresar
                              'caja_por_tiempo': PythonExpression(
                                  ["'false' if '", ruta, "' == 'true' else 'true'"])}.items(),
            condition=UnlessCondition(robot_simple)),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(mundo_simple),
            launch_arguments={'mundo': 'escenarioLab', 'control': 'false'}.items(),
            condition=IfCondition(robot_simple)),
        # Obstaculos con el robot simple: mismos archivos y tiempos (reloj real) que
        # gazebo_escenarioLab.launch.py, recorridos 6 s porque gazebo_simple inserta
        # el robot a los 6 s. La caja se queda a los 35 s, como en el original.
        TimerAction(period=11.0, condition=simple_persona, actions=[
            Node(package='ros_gz_sim', executable='create', output='screen',
                 arguments=['-file', persona_fija_sdf, '-name', 'persona_fija'])]),
        # Persona que cruza (persona_fija:=false): aparece, se detiene en el centro
        # del pasillo, regresa y desaparece. Con la VM lenta puede irse antes de
        # que llegue el robot (por eso persona_fija es el valor por defecto).
        TimerAction(period=21.0, condition=simple_persona_cruza, actions=[
            Node(package='ros_gz_sim', executable='create', output='screen',
                 arguments=['-file', persona_sdf, '-name', 'persona_geometrica'])]),
        TimerAction(period=25.5, condition=simple_persona_cruza, actions=[mover_persona(0.0)]),
        TimerAction(period=31.0, condition=simple_persona_cruza, actions=[mover_persona(-0.15)]),
        TimerAction(period=35.5, condition=simple_persona_cruza, actions=[mover_persona(0.0)]),
        TimerAction(period=36.0, condition=simple_persona_cruza, actions=[
            Node(package='ros_gz_sim', executable='remove', output='screen',
                 parameters=[{'world_name': 'escenarioLab',
                              'entity_name': 'persona_geometrica',
                              'entity_type': 'MODEL'}])]),
        # Sin ruta (manejo manual): caja por tiempo en (2.40, -0.25), como el original
        TimerAction(period=35.0, condition=simple_caja_tiempo, actions=[
            Node(package='ros_gz_sim', executable='create', output='screen',
                 arguments=['-file', obstaculo_sdf, '-name', 'obstaculo_regreso'])]),
        # Con ruta: la caja aparece hasta que el robot regresa (wp 5), en (4.00, -0.25),
        # lejos de los ArUco, para no estorbar la inspeccion (ambos modelos de robot)
        Node(package='robot_description', executable='caja_regreso_lab.py',
             output='screen', parameters=[sim], condition=caja_al_regreso),

        # 2. Componentes
        Node(package='colmibot_inspect', executable='tof_to_range',
             output='screen', parameters=[sim]),
        Node(package='joy', executable='joy_node', output='screen'),
        # Control PS para MANUAL: mantener X y mover el stick. Publica solo
        # mientras se mantiene X, asi convive con el teclado en /cmd_vel_teleop.
        # mode_manager solo lo deja pasar en MANUAL (max 0.2 m/s, 0.5 rad/s).
        Node(package='colmibotbasics', executable='colmibot_controller',
             output='screen',
             remappings=[('/cmd_vel', '/cmd_vel_teleop')]),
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
        Node(package='colmibotbasics', executable='ruta_escenarioLab',
             output='screen',
             parameters=[{'inspeccion_aruco': inspeccion}],
             remappings=[('/cmd_vel', '/cmd_vel_auto')],
             condition=IfCondition(ruta)),
        # Inspeccion del punto de control: solo se mueve cuando la ruta llama a
        # ~/iniciar. Publica en /cmd_vel_auto, asi que pasa por mode_manager
        # (AUTO, limite 0.3 m/s) y safety_stop como la ruta.
        # target_distance 0.40: el ToF central queda a ~0.36 m de las cajas,
        # arriba del umbral de safety_stop (frena < 0.28, libera > 0.33).
        Node(package='colmibotbasics', executable='alinear_aruco',
             output='screen',
             parameters=[sim, {'auto_start': False,
                               'cmd_vel_topic': '/cmd_vel_auto',
                               'target_distance': 0.40}],
             condition=IfCondition(inspeccion)),

        # Panel de operador (Tkinter): modo AUTO/MANUAL, botones para volver a AUTO,
        # pasar a MANUAL y paro de emergencia, y cajas por punto de control.
        Node(package='colmibotbasics', executable='panel_inspeccion',
             output='screen', condition=IfCondition(LaunchConfiguration('panel'))),

        # 4. Seguridad
        Node(package='colmibot_inspect', executable='safety_stop',
             output='screen', parameters=[sim]),
    ])