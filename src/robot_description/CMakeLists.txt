cmake_minimum_required(VERSION 3.8)
project(robot_description)
find_package(ament_cmake REQUIRED)
install(DIRECTORY urdf meshes launch rviz config worlds models
  DESTINATION share/${PROJECT_NAME})
ament_package()
install(PROGRAMS
  scripts/obstaculos_escenario1.py
  scripts/caja_regreso_lab.py
  DESTINATION lib/${PROJECT_NAME}
)