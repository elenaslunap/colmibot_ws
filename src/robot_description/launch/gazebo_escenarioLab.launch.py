import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (
    AppendEnvironmentVariable,
    DeclareLaunchArgument,
    ExecuteProcess,
    IncludeLaunchDescription,
    TimerAction,
)
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PythonExpression
from launch_ros.actions import Node


def generate_launch_description():
    pkg = get_package_share_directory("robot_description")
    urdf_path = os.path.join(pkg, "urdf", "robot_description.urdf")
    with open(urdf_path) as f:
        robot_description = f.read().replace("package://robot_description", f"file://{pkg}")

    bridge_config = os.path.join(pkg, "config", "gz_bridge.yaml")
    world_path = os.path.join(pkg, "worlds", "escenarioLab.sdf")
    persona_sdf = os.path.join(pkg, "worlds", "persona_geometrica.sdf")
    persona_fija_sdf = os.path.join(pkg, "worlds", "persona_fija.sdf")
    obstaculo_sdf = os.path.join(pkg, "worlds", "obstaculo_regreso.sdf")
    gz_launch = os.path.join(get_package_share_directory("ros_gz_sim"), "launch", "gz_sim.launch.py")

    obstaculos_arg = DeclareLaunchArgument(
        "obstaculos",
        default_value="true",
        description="Activa (true) o desactiva (false) la persona y el obstaculo de regreso",
    )
    caja_por_tiempo_arg = DeclareLaunchArgument(
        "caja_por_tiempo",
        default_value="true",
        description="true: caja roja en (2.40, -0.25) a los 35 s; false: no la crea aqui "
                    "(colmibot_escenarioLab con ruta:=true la crea al regresar, caja_regreso_lab)",
    )
    usar_obstaculos = IfCondition(PythonExpression([
        "'", LaunchConfiguration("obstaculos"), "' == 'true' and '",
        LaunchConfiguration("caja_por_tiempo"), "' == 'true'"]))

    persona_fija_arg = DeclareLaunchArgument(
        "persona_fija",
        default_value="true",
        description="true: persona quieta sobre la ruta en (4.50, -0.25) hasta que el operador "
                    "la quite; false: persona que cruza con timers de reloj real",
    )
    # La persona fija no depende del RTF: aparece al inicio y se queda.
    usar_persona_fija = IfCondition(PythonExpression([
        "'", LaunchConfiguration("obstaculos"), "' == 'true' and '",
        LaunchConfiguration("persona_fija"), "' == 'true'"]))
    # La persona que cruza usa TimerAction (reloj real): con RTF ~0.4 se va antes
    # de que llegue el robot. Queda como opcion con persona_fija:=false.
    usar_persona_cruza = IfCondition(PythonExpression([
        "'", LaunchConfiguration("obstaculos"), "' == 'true' and '",
        LaunchConfiguration("persona_fija"), "' == 'false'"]))

    crear_persona_fija = Node(
        package="ros_gz_sim",
        executable="create",
        output="screen",
        arguments=["-file", persona_fija_sdf, "-name", "persona_fija"],
    )

    crear_persona = Node(
        package="ros_gz_sim",
        executable="create",
        output="screen",
        arguments=["-file", persona_sdf, "-name", "persona_geometrica"],
    )

    detener_persona_centro = ExecuteProcess(
        cmd=[
            "gz", "topic",
            "-t", "/model/persona_geometrica/cmd_vel",
            "-m", "gz.msgs.Twist",
            "-p", "linear: {y: 0.0}",
        ],
        output="screen",
    )

    regresar_persona = ExecuteProcess(
        cmd=[
            "gz", "topic",
            "-t", "/model/persona_geometrica/cmd_vel",
            "-m", "gz.msgs.Twist",
            "-p", "linear: {y: -0.15}",
        ],
        output="screen",
    )

    detener_persona_origen = ExecuteProcess(
        cmd=[
            "gz", "topic",
            "-t", "/model/persona_geometrica/cmd_vel",
            "-m", "gz.msgs.Twist",
            "-p", "linear: {y: 0.0}",
        ],
        output="screen",
    )

    eliminar_persona = Node(
        package="ros_gz_sim",
        executable="remove",
        output="screen",
        parameters=[{
            "world_name": "escenarioLab",
            "entity_name": "persona_geometrica",
            "entity_type": "MODEL",
        }],
    )

    crear_obstaculo = Node(
        package="ros_gz_sim",
        executable="create",
        output="screen",
        arguments=["-file", obstaculo_sdf, "-name", "obstaculo_regreso"],
    )

    return LaunchDescription([
        obstaculos_arg,
        persona_fija_arg,
        caja_por_tiempo_arg,
        AppendEnvironmentVariable("GZ_SIM_RESOURCE_PATH", os.path.dirname(pkg)),
        AppendEnvironmentVariable("GZ_SIM_RESOURCE_PATH", os.path.join(pkg, "models")),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(gz_launch),
            launch_arguments={"gz_args": f"-r {world_path}"}.items(),
        ),
        Node(
            package="robot_state_publisher",
            executable="robot_state_publisher",
            output="screen",
            parameters=[{"robot_description": robot_description, "use_sim_time": True}],
        ),
        Node(
            package="ros_gz_sim",
            executable="create",
            output="screen",
            arguments=[
                "-topic", "robot_description",
                "-name", "colmibot",
                "-x", "5.5",
                "-y", "0.25",
                "-z", "0.1",
                "-Y", "-1.5708",
            ],
        ),
        # Secuencia sincronizada tras apertura de GUI
        TimerAction(period=5.0, actions=[crear_persona_fija], condition=usar_persona_fija),
        TimerAction(period=15.0, actions=[crear_persona], condition=usar_persona_cruza),
        TimerAction(period=19.5, actions=[detener_persona_centro], condition=usar_persona_cruza),
        TimerAction(period=25.0, actions=[regresar_persona], condition=usar_persona_cruza),
        TimerAction(period=29.5, actions=[detener_persona_origen], condition=usar_persona_cruza),
        TimerAction(period=30.0, actions=[eliminar_persona], condition=usar_persona_cruza),
        TimerAction(period=35.0, actions=[crear_obstaculo], condition=usar_obstaculos),

        Node(
            package="ros_gz_bridge",
            executable="parameter_bridge",
            output="screen",
            parameters=[{"config_file": bridge_config, "use_sim_time": True}],
        ),
        # El control PS (joy_node + play_station_turtle_controller) ya no se lanza aqui:
        # este archivo es solo el AMBIENTE (mundo, robot, puente, obstaculos).
        # El sistema completo (control PS, freno, modos, ruta) se lanza con:
        #   ros2 launch colmibot_inspect colmibot_escenarioLab.launch.py
    ])