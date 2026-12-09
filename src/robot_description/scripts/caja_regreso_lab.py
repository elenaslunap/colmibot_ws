#!/usr/bin/env python3
"""Caja roja de regreso de escenarioLab, activada por la ruta (no por tiempo).

Con un temporizador de reloj real, en la VM lenta la caja aparecia en
(2.40, -0.25) cuando el robot aun iba de ida y estorbaba la inspeccion del
ArUco 1 (x = 3.00). Este nodo espera a que ruta_escenarioLab publique en
/ruta/estado que va al waypoint de regreso (wp=5, de x = 0.25 a x = 5.50) y
solo entonces crea la caja, lejos de los dos ArUco: por defecto en
(4.00, -0.25), 1 m despues del ArUco 1 en el camino de regreso.

Quitarla (simula al operador):
  ros2 run ros_gz_sim remove --ros-args -p world_name:=escenarioLab -p entity_name:=obstaculo_regreso
"""
import re
import subprocess

import rclpy
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile
from std_msgs.msg import String


CAJA_SDF = """<?xml version="1.0" ?>
<sdf version="1.8">
  <model name="obstaculo_regreso">
    <static>true</static>
    <link name="caja_obstaculo">
      <pose>0 0 0.20 0 0 0</pose>
      <collision name="col">
        <geometry><box><size>0.35 0.35 0.40</size></box></geometry>
      </collision>
      <visual name="vis">
        <cast_shadows>false</cast_shadows>
        <geometry><box><size>0.35 0.35 0.40</size></box></geometry>
        <material>
          <ambient>0.80 0.15 0.15 1</ambient>
          <diffuse>0.85 0.20 0.20 1</diffuse>
        </material>
      </visual>
    </link>
  </model>
</sdf>
"""


class CajaRegresoLab(Node):
    def __init__(self):
        super().__init__('caja_regreso_lab')
        self.x = float(self.declare_parameter('x', 4.00).value)
        self.y = float(self.declare_parameter('y', -0.25).value)
        # Waypoint de la ruta en el que aparece (5 = regreso por el pasillo)
        self.wp_activacion = int(self.declare_parameter('wp_activacion', 5).value)

        self.sdf_path = '/tmp/colmibot_obstaculo_regreso_lab.sdf'
        with open(self.sdf_path, 'w') as f:
            f.write(CAJA_SDF)

        self.creada = False
        latched = QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL)
        self.create_subscription(String, '/ruta/estado', self.on_estado, latched)
        self.get_logger().info(
            f'Caja de regreso: aparecera en ({self.x}, {self.y}) '
            f'cuando la ruta vaya al wp {self.wp_activacion}.')

    def on_estado(self, msg):
        if self.creada:
            return
        m = re.search(r'wp=(\d+)', msg.data)
        if m and int(m.group(1)) >= self.wp_activacion:
            subprocess.Popen([
                'ros2', 'run', 'ros_gz_sim', 'create',
                '-file', self.sdf_path, '-name', 'obstaculo_regreso',
                '-x', str(self.x), '-y', str(self.y), '-z', '0.0'])
            self.creada = True
            self.get_logger().info(
                f'Caja roja creada en ({self.x}, {self.y}). Al quitarla, presiona Volver a AUTO.')


def main(args=None):
    rclpy.init(args=args)
    nodo = CajaRegresoLab()
    try:
        rclpy.spin(nodo)
    except KeyboardInterrupt:
        pass
    finally:
        nodo.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
