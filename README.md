# Proyecto final
**Autores:** 
- Elena Sofía Luna Palacio
- Luis Gerardo Godfrey Castañeda
- Tania Ariadna Dominguez Palma

## Inicio rápido

Guía para levantar el sistema completo del Colmibot en simulación (escenario `escenarioLab`, con ruta automática, freno por obstáculo y modo automático/manual) en unos minutos. El detalle de cada parte está en las secciones de abajo (ver el [mapa del README](#mapa-del-readme)).

### 1. Requisitos

- Ubuntu 24.04 con **ROS 2 Jazzy** y **Gazebo Harmonic**.
- Dependencias (una sola vez):

  ```bash
  sudo apt update
  sudo apt install -y ros-jazzy-ros-gz ros-jazzy-joy ros-jazzy-teleop-twist-keyboard \
                      ros-jazzy-robot-state-publisher ros-jazzy-cv-bridge \
                      ros-jazzy-rqt-image-view ros-jazzy-aruco-opencv python3-tk
  ```

### 2. Descargar y compilar

```bash
git clone https://github.com/GerGodfrey/colmibot_ws.git ~/Documents/colmibot_ws   # ajusta la ruta si usas otra
cd ~/Documents/colmibot_ws
colcon build --symlink-install
source install/setup.bash
```

> **`source install/setup.bash` se hace en cada terminal nueva** y otra vez después de cada `colcon build`. Para no olvidarlo: `echo "source ~/Documents/colmibot_ws/install/setup.bash" >> ~/.bashrc` (ajusta la ruta).

#### Actualizar a la versión más nueva (al empezar cada sesión)

Trae lo último de `main`, compila, revisa que los archivos no tengan errores y que no haya una simulación vieja abierta:

```bash
cd ~/Documents/colmibot_ws
git switch main && git pull                  # lo más nuevo del equipo
colcon build --symlink-install               # compila los cambios
source install/setup.bash                    # carga los paquetes en esta terminal
python3 -m py_compile src/colmibot_inspect/colmibot_inspect/*.py src/colmibot_inspect/launch/*.py && echo OK   # debe imprimir OK
pgrep -af "gz sim"                           # debe salir vacío
```

| Línea | Para qué |
|---|---|
| `git switch main && git pull` | Cambia a `main` y baja los cambios que subió el equipo. Si trabajas en una rama, haz `git pull` en tu rama |
| `colcon build --symlink-install` | Compila. Hace falta después de un pull o si cambian `setup.py`, `package.xml` o hay archivos nuevos |
| `source install/setup.bash` | Esta terminal conoce los paquetes recién compilados (repetirlo en cada terminal abierta) |
| `python3 -m py_compile ... && echo OK` | Revisa la sintaxis de los nodos y del launch **sin** abrir Gazebo. Si falla, muestra el archivo y la línea con el error |
| `pgrep -af "gz sim"` | Si imprime algo, hay una simulación anterior viva: ciérrala (`Ctrl+C` en su terminal o `pkill -f "gz sim"`) antes de lanzar |

### 3. Lanzar el sistema completo

Antes de lanzar, revisa que no haya otra simulación abierta (debe salir vacío):

```bash
pgrep -af "gz sim"
```

**Terminal 1**, robot + mundo + freno + modos + ruta:

```bash
export LIBGL_ALWAYS_SOFTWARE=1          # VirtualBox / VMware: render por software
ros2 launch colmibot_inspect colmibot_escenarioLab.launch.py ruta:=true
```

> **Parallels (Mac ARM):** además exporta `export GALLIUM_DRIVER=llvmpipe MESA_LOADER_DRIVER_OVERRIDE=kms_swrast` (ver "Sensor 3: Cámara").

| Variante | Comando |
|---|---|
| Ruta automática con obstáculos (persona fija + caja) | `ros2 launch colmibot_inspect colmibot_escenarioLab.launch.py ruta:=true` |
| Solo manejar a mano (sin ruta) | `ros2 launch colmibot_inspect colmibot_escenarioLab.launch.py` |
| Pasillo despejado | agregar `obstaculos:=false` |
| Persona que cruza (timers) en lugar de persona fija | agregar `persona_fija:=false` |
| VM sin GPU (Parallels): robot sin mallas, mismos obstáculos | agregar `robot_simple:=true` |
| Sin inspección (en cada punto de control espera 3 s, como antes) | agregar `inspeccion:=false` |
| Sin panel de operador / sin ventanas de `box_detector` | agregar `panel:=false` / `ver_cajas:=false` |

Qué esperar: se abren Gazebo, el **panel de operador** y una ventana de `box_detector`. El robot sale del almacén y avanza por el pasillo. En cada punto de control se alinea al ArUco, retrocede a 1.25 m, toma la foto y regresa; la cuenta de cajas aparece en el panel. Ante la persona **frena**, pasa a **MANUAL** y el panel suena y registra una **obstrucción**.

### 4. Operar el robot

**Panel de operador** (se abre con el launch; `panel:=false` lo quita):

- **Modo:** AUTO en verde, MANUAL en naranja con la hora a la que entró; suena al pasar a MANUAL.
- **Alertas:** paro de emergencia y obstáculo enfrente.
- **Botones:** **Volver a AUTO** (solo si los ToF ven el camino libre; si no, el panel dice qué sensor), **Pasar a MANUAL** y **PARO / Liberar paro**.
- **Estado:** de la ruta (p. ej. `AVANZAR wp=3`) y de la inspección.
- **Cajas por punto de control:** número de cajas de la última foto de cada ArUco y el total.
- **Obstrucciones en la ruta:** objetos no contemplados que frenaron al robot en AUTO mientras avanzaba o giraba (no cuentan los de la inspección ni los de MANUAL). Cada una muestra la hora, el waypoint al que iba, cuánto estuvo bloqueado y si se despejó sola o hubo que pasar a MANUAL.

**Control de PlayStation** (solo en MANUAL): mantener **X** y mover el stick derecho. Sin X el robot no se mueve.

**Terminal 2** (opcional), manejar con el teclado cuando esté en MANUAL (mantener la tecla: `i` adelante, `,` atrás, `j`/`l` girar, `k` alto):

```bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args -p speed:=0.1 -p turn:=0.5 -r cmd_vel:=/cmd_vel_teleop
```

**Terminal 3**, comandos del operador:

| Para… | Comando |
|---|---|
| Quitar la persona del pasillo | `ros2 run ros_gz_sim remove --ros-args -p world_name:=escenarioLab -p entity_name:=persona_fija` |
| Quitar la caja roja | `ros2 run ros_gz_sim remove --ros-args -p world_name:=escenarioLab -p entity_name:=obstaculo_regreso` |
| Ver las fotos de inspección | `ls ~/colmibot_fotos` |
| Ver el modo sin el panel | `ros2 topic echo /mode --qos-durability transient_local --qos-reliability reliable` |
| Volver a AUTO (solo si los sensores ven el camino libre) | `ros2 service call /colmibot/resume_auto std_srvs/srv/Trigger` |
| Pasar a MANUAL | `ros2 service call /colmibot/request_manual std_srvs/srv/Trigger` |
| Paro de emergencia / liberarlo (queda en MANUAL) | `ros2 service call /colmibot/estop std_srvs/srv/SetBool "{data: true}"` / `"{data: false}"` |
| Ver el registro de cambios de modo | `tail ~/colmibot_logs/modos.csv` |

Los servicios de la tabla hacen lo mismo que los botones del panel.

Recorrido típico: frena ante la persona (obstrucción #1) → la quitas → **Volver a AUTO** → inspecciona el punto de control 2 → frena ante la caja (obstrucción #2) → la quitas o la rodeas con el control → **Volver a AUTO** → termina la ruta.

### 5. Si algo falla

| Síntoma | Causa probable | Solución |
|---|---|---|
| El robot no se mueve | Falta `ruta:=true`, o está en MANUAL | Revisar el panel; si dice `MANUAL`, **Volver a AUTO** |
| `resume_auto` responde `success=False` | Un ToF ve algo cerca | Alejar el robot con el teclado y repetir (el mensaje dice qué sensor) |
| `Package ... not found` / `No executable found` | Falta compilar o el `source` en esa terminal | `colcon build --symlink-install` y `source install/setup.bash` |
| Gazebo raro, "Moved backwards in time" o nodos congelados | Quedó una simulación anterior | `Ctrl+C` en la terminal 1, `pgrep -af "gz sim"` vacío y relanzar |
| Un objeto no se ve en Gazebo pero el robot frena | Con render por software, los modelos que aparecen después pueden no dibujarse | Revisar el *Entity Tree* de Gazebo: el objeto existe |
| `ros2 topic echo /mode` no imprime nada | Faltan las opciones de QoS | Usar el comando exacto de la terminal 3 |
| El panel dice `SIN DATOS` | `mode_manager` no arrancó | Revisar el log de la terminal 1 |
| El panel no abre (`No module named tkinter`) | Falta Tk | `sudo apt install python3-tk` |
| El control PS no mueve el robot | No está en MANUAL, no se mantiene X, o el control no está conectado | `ros2 topic echo /joy`: al presionar X debe cambiar `buttons[0]` |
| Error de sintaxis al lanzar | Archivo editado con un error | `python3 -m py_compile <archivo.py> && echo OK` antes de lanzar |

### Mapa del README

| Sección | Qué encuentras |
|---|---|
| Teleoperación con joystick (Turtlesim) | Control de PlayStation con `joy` |
| Gemelo digital Colmibot | URDF desde el CAD y RViz |
| Integración del Colmibot en Gazebo | Simulación, DiffDrive y puente ROS–Gazebo |
| Escenario de prueba en Gazebo | Mundo `prueba.sdf` |
| Sensores en simulación | IMU, ToF ×3 y cámara (detector de cajas) |
| Escenarios / Rutas / Obstáculos | `escenario1`, `escenarioLab`, rutas automáticas y obstáculos |
| Paro por obstáculo, foto y decisión (H2 y H3) | Arquitectura por capas, freno, modo automático/manual, experimento de frenado, limitaciones y preguntas abiertas |

## Teleoperación con joystick comercial Turtlesim 
### Descripción breve
En esta actividad se implementó la comunicación entre un control de videojuego y ROS 2 mediante el paquete `joy`. Se desarrolló un nodo controlador que procesa las lecturas analógicas del joystick para convertirlas en comandos de velocidad (`geometry_msgs/msg/Twist`) y operar el simulador **Turtlesim**. Finalmente, se creó un archivo *launch* para automatizar el inicio de todos los nodos del sistema.

### Funcionamiento
- **Tópicos utilizados:** 
  - `/joy`: Recibe el estado del control mediante el mensaje `sensor_msgs/msg/Joy`. Utilizamos el arreglo de AXES, específicamente los índices 3 y 4 para los ejes X y Y del joystick elegido.
  - `/turtle1/cmd_vel`: Publica comandos de movimiento a la tortuga mediante el mensaje `geometry_msgs/msg/Twist`.

- **Nodos involucrados:**
  - `joy_node`: Captura los eventos del joystick comercial y los publica en `/joy`.
  - `play_station_turtle_controller`: Escucha el tópico `/joy`, extrae los valores de los ejes analógicos (`axes[3]` y `axes[4]`), los escala e interpreta para generar velocidades lineales y angulares, y los publica en `/turtle1/cmd_vel`.
  - `turtlesim_node`: Nodo de simulación gráfica que recibe las velocidades y mueve la tortuga.

### Comandos utilizados
Para ejecutar el proyecto desde una terminal
```bash
ros2 launch colmibotbasics play_station_turtle_controller.launch.py
```

### Problemas encontrados
**Problema**: La computadora no reconocía el control de Play Station.

**Solucion**: Cambiar de cable mini usb. Identificar uno que fuera de datos, no solo de carga.

### Video de funcionamiento
https://drive.google.com/file/d/1xeWZEY9VAiEY9kjB-hVeuJiEwnarTBqq/view?usp=sharing

## Gemelo Digital Colmibot
### Descripción breve
En esta actividad se creó un gemelo digital del colmibot basado en el diseño de CAD y se integró con ROS2 para poder visualizarlo con Rviz (una herramienta de visualización 3D). Para ello se convirtieron las piezas y sus "mates" en 15 links y 12 joints de URDF (código XML que define al robot).

### Herramientas
- SolidWorks: para procesar el diseño de CAD original
- STL y DAE: la geometría de las piezas
- sw2robot: exportador de SolidWorks para la creación de las mallas
- URDF: los componentes del robot y las relaciones entre estos
- ROS2 Jazzy: creación del modelo del robot
  + `joint_state_publisher`: nodo que permite modificar manualmente el valor de los *joints* (específicamente las de las ruedas) a través de una GUI u luego las publica en el tópico `/joint_states`.
  + `robot_state_publisher`: nodo encargado de calcular y publicar la posición de los componentes del robot a través del tópico `/tf_static`. Utiliza la información recibida en el tópico `/joint_states` para calcular transformaciones de los componentes y las publica en el tópico `/tf`. Además, este nodo publica la descripción del robot (URDF) a través del tópico `/robot_description`.
  + `rviz2`: permite mostrar el robot de forma gráfica.
    
### Implementación
Con base en los diseños de CAD se utilizó sw2robot para exportar los componentes al formato URDf. Así, se generaron los archivos STL que guardan la geometría de las piezas del robot. El archivo generado `robot_description.urdf` esta conformado por 15 *links* (la estructura física del robot) y 14 *joints* (las relaciones entre los componentes), de los cuales 12 son de tipo *fixed* i.e. una conexión rígida, y 2, las llantas, son de tipo *continuous* i.e. permiten una rotación sin límites del ángulo. Además, este archivo contiene las características físicas de los componentes y la referencia a su *mesh* (su archivo STL) y se utiliza como elemento raíz (sistema de referencia) a `base_link` (CLM_Base_2 en SolidWorks). 

Posteriormente se creó el archivo `display.launch.py` el cual llama de forma automática a los tres nodos: `joint_state_publisher`, `robot_state_publisher` y `rviz2`.

### Comandos para ejecución
Primero para descargar paquetes y dependencias:
```
sudo apt update
sudo apt install ros-jazzy-robot-state-publisher \
                 ros-jazzy-joint-state-publisher-gui \
                 ros-jazzy-rviz2 \
```
Para compilar el paquete robot_description:
```
source /opt/ros/jazzy/setup.bash
colcon build --symlink-install --packages-select robot_description
```
Para cargar el workspace:
```
source install/setup.bash
```
Y, por último, para ejecutar el modelo de ROS2:
```
ros2 launch robot_description display.launch.py
```
Si aparece vacía la visualización, usar el siguiente comando:
```
LIBGL_ALWAYS_SOFTWARE=1 ros2 launch robot_description display.launch.py
```

### Problemas, soluciones y limitaciones
- Como SolidWorks no es nativo de MacOS, primero se intentó crear el archivo URDF desde CAD Oneshape. Sin embargo, una limitación de este es que los *mates* no se importan directamente. Por lo tanto, se decidió usar una máquina con Windows y SolidWorks.
- Una simplificación que se le hizo al robot fue mantener todos los elementos fijos excepto por las dos ruedas principales. Esto inlcuye a las "ruedas locas" para poder enforcarnos en un solo tipo de movimiento.
- Se buscó solo representar la geometría del robot, no necesariamente cómo se movería y su relación con el motor (un desplazamiento físico).
- Se quitaron muchos de los elementos electrónicos que para la visualización no eran necesarios, dejando solo la estuctura general.

### Link al video
https://itam2-my.sharepoint.com/personal/tania_dominguez_itam_mx/_layouts/15/stream.aspx?id=%2Fpersonal%2Ftania%5Fdominguez%5Fitam%5Fmx%2FDocuments%2F1%20ITAM%2F11vo%20semestre%2FSeminario%20de%20Titulaci%C3%B3n%2FactividadROSSolid%2FVideoROS%2DSolid%2Emp4&ga=1&referrer=StreamWebApp%2EWeb&referrerScenario=AddressBarCopied%2Eview%2E2aafc7c3%2Df40c%2D48a9%2Da409%2Da97c622bbd1a


## Integración del Colmibot en Gazebo
### Descripción breve
En esta actividad se integró el modelo del Colmibot (paquete `robot_description`) en **Gazebo Harmonic**, un simulador con física (gravedad, fricción, colisiones), para poder moverlo como un robot diferencial. El robot se controla con el mismo joystick comercial y el mismo nodo de la actividad de Turtlesim, conectando sus comandos de velocidad con la simulación mediante `ros_gz_bridge`.

Un mismo archivo URDF sirve para visualizar y para simular: `robot_state_publisher` lo lee y lo publica en el tópico `/robot_description`, junto con la posición de cada pieza en `/tf`. RViz toma esa información para **visualizar** el robot y Gazebo la toma para **simularlo con física**. Las etiquetas `<gazebo>` que se agregaron al final del URDF solo las interpreta Gazebo; RViz las ignora.

### Herramientas
- **Gazebo Harmonic**: simulador de física compatible con ROS 2 Jazzy.
- **ros_gz_sim**: abre Gazebo y crea (*spawn*) el robot en el mundo a partir del URDF.
- **ros_gz_bridge**: puente que traduce tópicos entre ROS 2 y Gazebo, ya que usan sistemas de mensajes distintos.
- **Plugin DiffDrive** (`gz-sim-diff-drive-system`): convierte comandos de velocidad (`Twist`) en el giro de cada llanta.
- **Plugin JointStatePublisher** (`gz-sim-joint-state-publisher-system`): publica el ángulo de las llantas.
- **joy**: lee el control y publica su estado en `/joy`.
- **colmibotbasics**: nuestro nodo de la actividad de Turtlesim, reutilizado sin cambios en su lógica.

### Modificaciones al modelo
Todas se hicieron sobre `robot_description.urdf`.

#### 1. Eje de giro de las llantas
En los dos *joints* `continuous` se cambió `<axis xyz="1 0 0"/>` por `<axis xyz="-1 0 0"/>`.

`<axis>` define alrededor de qué línea gira la llanta y hacia qué lado es el giro positivo, según la **regla de la mano derecha** (el pulgar apunta en la dirección del eje y los dedos indican el sentido positivo). En ROS el robot usa la convención **x hacia adelante, y hacia la izquierda, z hacia arriba**, por lo que para avanzar las llantas deben girar en positivo alrededor de un eje que apunte a la izquierda (+y).

Al calcular la orientación de los ejes exportados desde SolidWorks, ambos apuntaban hacia la derecha (-y). Como el plugin DiffDrive envía velocidad positiva a ambas llantas para avanzar, el robot se movía en reversa. Al invertir el eje, una velocidad positiva hace avanzar al robot. En RViz el único efecto es que el slider gira la llanta en sentido contrario.

#### 2. Fricción
```xml
<gazebo reference="CLM_Llanta60mmD_1"><mu1>1.0</mu1><mu2>1.0</mu2></gazebo>
<gazebo reference="CLM_RuedaLoca_1"><mu1>0.0</mu1><mu2>0.0</mu2></gazebo>
```
`reference` indica la pieza a la que se aplica y `mu1`/`mu2` son los coeficientes de fricción en dos direcciones.
- **Llantas (1.0)**: tienen agarre con el piso; sin fricción patinarían en su lugar.
- **Ruedas locas (0.0)**: en el modelo son fijas (no giran), por lo que con fricción arrastrarían y frenarían al robot. Con fricción cero se deslizan y se comportan como una rueda loca de bola, que rueda en cualquier dirección.

#### 3. Plugin DiffDrive (motor virtual)
Convierte una orden de "avanza a X m/s y gira a Y rad/s" en la velocidad de cada llanta. Con el radio y la separación de las llantas calcula cuánto debe girar cada una: si ambas giran igual el robot avanza recto, y si una gira más rápido que la otra el robot da vuelta.

| Parámetro | Valor | Significado |
|---|---|---|
| `left_joint` / `right_joint` | joints de `CLM_Llanta60mmD_1` / `CLM_Llanta60mmD_2` | Uniones de la llanta izquierda y derecha |
| `wheel_radius` | 0.03 m | Radio de la llanta (60 mm de diámetro) |
| `wheel_separation` | 0.174 m | Distancia entre llantas, medida del CAD |
| `max_linear_velocity` | 0.5 m/s | Límite de avance; el nodo del joystick puede pedir hasta 2 m/s, excesivo para un robot de 20 cm |
| `max_angular_velocity` | 3.0 rad/s | Límite de giro |
| `topic` | `/cmd_vel` | Tópico donde recibe las órdenes de velocidad |
| `odom_topic` | `/odom` | Tópico donde publica la posición estimada del robot |
| `tf_topic`, `frame_id`, `child_frame_id` | `/tf`, `odom`, `base_link` | Publica la transformada `odom → base_link`: dónde está el robot respecto a su punto de partida |

#### 4. Plugin JointStatePublisher
Publica en `/joint_states` cuánto ha girado cada llanta dentro de Gazebo; es lo mismo que hacían los sliders en RViz, pero ahora lo calcula la simulación. Así `robot_state_publisher` conoce el ángulo real de las llantas, lo que permite, por ejemplo, ver el robot en RViz y Gazebo al mismo tiempo.

#### 5. Masas
Se usan las masas e inercias reales exportadas desde el CAD actualizado (aprox. 2.27 kg en total).

#### Archivos agregados
- `config/gz_bridge.yaml`: tópicos que traduce el puente y su dirección.
- `launch/gazebo.launch.py`: arranca todo el sistema.
- Dependencias en `package.xml` (`ros_gz_sim`, `ros_gz_bridge`, `joy`, `colmibotbasics`) y la carpeta `config` en `CMakeLists.txt`.

#### La carpeta `config` y su instalación
`config` es una carpeta nueva para los **archivos de configuración** del paquete (es una convención de ROS). Contiene `gz_bridge.yaml`, la lista de tópicos que el puente traduce entre ROS 2 y Gazebo y en qué dirección.

ROS no usa los archivos de `src/` directamente, sino la copia que `colcon build` deja en `install/`. La siguiente línea de `CMakeLists.txt` indica qué carpetas se copian:
```cmake
install(DIRECTORY urdf meshes launch rviz config
  DESTINATION share/${PROJECT_NAME})
```
```
src/robot_description/              install/robot_description/share/robot_description/
├── urdf/        ──── se copia ───→ ├── urdf/
├── meshes/      ──── se copia ───→ ├── meshes/
├── launch/      ──── se copia ───→ ├── launch/
├── rviz/        ──── se copia ───→ ├── rviz/
└── config/      ──── se copia ───→ └── config/
```
El launch busca el archivo en `install/.../config/gz_bridge.yaml`, por lo que si `config` no está en esa lista el puente no encuentra su configuración. **Regla:** cada carpeta nueva del paquete debe agregarse a esa línea de `CMakeLists.txt` y después recompilar.

### Arquitectura de comunicación
```
Control PS → joy_node → /joy → play_station_turtle_controller → /cmd_vel → ros_gz_bridge → DiffDrive (Gazebo) → llantas
Gazebo → /joint_states, /odom, /tf, /clock → ros_gz_bridge → robot_state_publisher
```
- **Nodos**
  - `joy_node`: publica el estado del control en `/joy`.
  - `play_station_turtle_controller`: convierte los ejes 3 y 4 del control en un mensaje `Twist`. En el launch se redirige su salida de `/turtle1/cmd_vel` a `/cmd_vel` (*remapping*), así que no fue necesario modificar su código.
  - `parameter_bridge` (`ros_gz_bridge`): traduce los tópicos entre ROS 2 y Gazebo.
  - `robot_state_publisher`: publica el URDF en `/robot_description` y calcula las transformadas de cada pieza.
  - `create` (`ros_gz_sim`): lee `/robot_description` y crea el robot en Gazebo.
- **Tópicos**

| Tópico | Tipo (ROS 2) | Dirección | Para qué |
|---|---|---|---|
| `/cmd_vel` | `geometry_msgs/msg/Twist` | ROS 2 → Gazebo | Velocidad lineal y angular del robot |
| `/joint_states` | `sensor_msgs/msg/JointState` | Gazebo → ROS 2 | Ángulo de las llantas |
| `/odom` | `nav_msgs/msg/Odometry` | Gazebo → ROS 2 | Posición estimada por el giro de las llantas |
| `/tf` | `tf2_msgs/msg/TFMessage` | Gazebo → ROS 2 | Transformada `odom → base_link` |
| `/clock` | `rosgraph_msgs/msg/Clock` | Gazebo → ROS 2 | Tiempo de la simulación (`use_sim_time`) |

### Comandos para ejecución
Instalar dependencias (una sola vez):
```
sudo apt update
sudo apt install ros-jazzy-ros-gz ros-jazzy-joy ros-jazzy-teleop-twist-keyboard
```
Compilar el workspace:
```
source /opt/ros/jazzy/setup.bash
colcon build --symlink-install
source install/setup.bash
```
Ejecutar la simulación con el joystick:
```
LIBGL_ALWAYS_SOFTWARE=1 ros2 launch robot_description gazebo.launch.py
```
El robot se mueve con el stick derecho: arriba/abajo para avanzar o retroceder, izquierda/derecha para girar.

Para probar sin control, en otra terminal (`i` avanza, `j`/`l` gira, `k` detiene):
```
source install/setup.bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

### Problemas, soluciones y limitaciones
- **Error de `colcon build` tras reorganizar el paquete**: al mover `robot_description` de `src/robot_description/robot_description/` a `src/robot_description/`, la compilación fallaba con *"The source directory ... does not exist"* porque `build/` e `install/` guardaban la ruta anterior.
  **Solución:** borrar los archivos generados (`rm -rf build install log`) y volver a compilar.
- **El nodo del joystick no arrancaba en un clon nuevo del repositorio**: al paquete `colmibotbasics` le faltaban `setup.cfg` (indica dónde instalar el ejecutable) y `colmibotbasics/__init__.py` (hace que Python reconozca la carpeta como paquete). Aparecían los errores *"libexec directory does not exist"* y *"No module named colmibotbasics"*.
  **Solución:** se agregaron ambos archivos al repositorio.
- **El robot avanzaba en reversa**: los ejes de las llantas exportados desde SolidWorks apuntaban hacia -y, por lo que una velocidad positiva hacía girar las llantas hacia atrás.
  **Solución:** invertir el eje de ambos *joints* (`<axis xyz="-1 0 0"/>`).
- **El robot no respondía a los comandos (`/cmd_vel` con 0 suscriptores)**: el puente mostraba *"failed to open file ... gz_bridge.yaml"* porque la carpeta `config` no estaba en la línea `install(DIRECTORY ...)` de `CMakeLists.txt` y no se copiaba a `install/`. Además, `colcon build` se ejecutó por error dentro de `src/robot_description/config`, lo que creó carpetas `build/install/log` en el lugar equivocado y no actualizó el workspace.
  **Solución:** agregar `config` a `CMakeLists.txt`, borrar las carpetas generadas dentro de `config` y compilar siempre desde la raíz del workspace.
- **Visualización deficiente en Gazebo dentro de la máquina virtual**: sin tarjeta gráfica real, Gazebo dibuja por software (`LIBGL_ALWAYS_SOFTWARE=1`) y el robot se ve con manchas y sin colores. Al probar el motor gráfico anterior (`--render-engine ogre`), la VM se quedó sin memoria y Gazebo se cerró.
  **Solución:** mantener el motor por defecto; la física y el movimiento no se ven afectados. Se recomienda asignar al menos 6–8 GB de RAM a la VM.
- **Velocidad excesiva del joystick**: el nodo de Turtlesim escala los ejes hasta 2 m/s, demasiado para un robot de 20 cm.
  **Solución:** limitar la velocidad en el plugin DiffDrive (`max_linear_velocity` 0.5 m/s), sin modificar el nodo.

**Limitaciones**
- Las ruedas locas se modelan fijas y con fricción cero en lugar de como esferas que giran; es suficiente para que el robot se desplace, pero no reproduce su comportamiento exacto.
- La odometría (`/odom`) se calcula solo con el giro de las llantas, por lo que acumula error si hay deslizamiento.
- Para usar el control dentro de la VM es necesario conectarlo a la máquina virtual (en VirtualBox: *Devices → USB*).

### Link al video
https://drive.google.com/file/d/1B5EPVo7lPgZjOoeS3nwbClFNNKDlH67F/view?usp=sharing


## Escenario de prueba en Gazebo
### Descripción breve
En esta actividad se creó el primer escenario de prueba del Colmibot: un mundo de Gazebo que imita un pasillo de una planta manufacturera con cajas apiladas, una tarima, un derrame de líquido y dos personas. Este escenario servirá para probar los sensores del robot (detección de obstáculos, cámara) y más adelante las rutas de inspección.

### Conceptos: mundo vs modelo
- **Mundo** (`.sdf`): describe la simulación completa. Define la física (gravedad, tamaño del paso de tiempo), la luz, el piso, los *plugins* del simulador y qué objetos hay y dónde están. Solo se carga un mundo a la vez.
- **Modelo**: un objeto individual y reutilizable (una tarima, una persona, el propio robot). Tiene su propia geometría, masa y colisiones. Un mismo modelo puede aparecer varias veces en uno o varios mundos.

Un objeto puede vivir en el mundo de dos formas:
1. **Definido dentro del mundo** con `<model>...</model>`: útil para figuras simples (cajas, cilindros) que solo se usan en ese mundo.
2. **Incluido desde una carpeta de modelos** con `<include><uri>model://pallet</uri></include>`: el mundo no copia el objeto, solo lo referencia. Gazebo busca una carpeta llamada `pallet` en las rutas de la variable de entorno `GZ_SIM_RESOURCE_PATH`. Se usa para objetos con mallas (`.dae`) y texturas, o que se reutilizan.

Cada modelo distingue dos geometrías:
- **`<visual>`**: lo que se dibuja (puede ser una malla detallada).
- **`<collision>`**: lo que usa la física para chocar (normalmente figuras simples, para que la simulación sea rápida). Si un objeto no tiene `<collision>`, el robot lo atraviesa.

Además, un modelo puede ser **estático** (`<static>true</static>`: no se mueve nunca, como una pared) o **dinámico** (tiene masa e inercia y la física lo puede empujar o tirar).

### Elementos del mundo `prueba.sdf`
El robot aparece en `(-1, 0)` mirando hacia +x, es decir, hacia la fila de cajas.

| Elemento | Tipo | Posición (x, y) | Colisión | Observaciones |
|---|---|---|---|---|
| `ground_plane` | Definido en el mundo, estático | (0, 0) | Sí | Piso de 100 × 100 m |
| `box_1` … `box_6` | Definidos en el mundo, dinámicos | x = 1, y de -0.35 a 0.35 | Sí | Dos filas de cajas de cartón (13.5–15 kg); obstáculo frente al robot. Cada caja tiene un tono distinto (75–100 % del cartón base) para que el detector de la cámara pueda separarlas |
| `sun` | Luz direccional | — | — | Luz con sombras. Dirección `0.5 0.3 -0.8`: llega desde atrás del robot e ilumina las caras de las cajas que ve la cámara (antes `-0.5 0.1 -0.9`, que las dejaba a contraluz) |
| `mi_pallet` | `model://pallet`, dinámico | (1, 2) | Sí (4 cajas simples) | Tarima de madera; la malla solo es visual |
| `liquido_derrame` | Definido en el mundo, estático | (1, 3) | **No** | Disco azul de 2 mm: el robot pasa por encima, solo la cámara lo puede detectar |
| `persona_randy` | `model://rescue_randy`, estático | (1, -1.55) | Sí (malla) | Maniquí realista con texturas |
| `persona_geometrica` | Definido en el mundo, estático | (1, -2.5) | Solo el cuerpo | Persona simplificada: cilindro (cuerpo) y esfera (cabeza) |

*Plugins* del mundo:
| Plugin | Para qué |
|---|---|
| `gz-sim-physics-system` | Simula la física (gravedad, choques) |
| `gz-sim-user-commands-system` | Permite crear y borrar objetos, por ejemplo hacer *spawn* del robot |
| `gz-sim-scene-broadcaster-system` | Envía la escena a la interfaz gráfica |
| `gz-sim-contact-system` | Detecta contactos entre objetos |
| `gz-sim-sensors-system` | Genera los datos de los sensores que necesitan render (cámara, lidar); se usará en la sección de sensores |

### Carpetas y archivos agregados
```
src/robot_description/
├── launch/
│   └── gazebo_worP.launch.py      ← abre Gazebo con prueba.sdf y mete al robot
├── worlds/
│   └── prueba.sdf                 ← el mundo
└── models/
    ├── pallet/
    │   ├── model.config           ← ficha del modelo: nombre, autor, qué .sdf cargar
    │   ├── model.sdf              ← definición: visual, colisión, masa
    │   ├── meshes/                ← geometría (pallet.dae) y textura (Bois_palette.jpg)
    │   └── thumbnails/            ← imágenes de vista previa
    └── rescue_randy/
        ├── model.config
        ├── model.sdf
        ├── meshes/                ← rescue_randy.dae
        ├── materials/             ← texturas (color, relieve, brillo) y script de material
        └── thumbnails/
```
Esta es la estructura estándar de un modelo de Gazebo: `model.config` y `model.sdf` son obligatorios; las demás carpetas las referencia el `model.sdf` con rutas del tipo `model://rescue_randy/meshes/rescue_randy.dae`. Rescue Randy es un modelo de [Gazebo Fuel](https://app.gazebosim.org/), la biblioteca pública de modelos de Open Robotics.

### Comandos para ejecución
```
cd ~/Documents/colmibot_ws
colcon build --symlink-install
source install/setup.bash
LIBGL_ALWAYS_SOFTWARE=1 ros2 launch robot_description gazebo_worP.launch.py
```

### Resultado
Mundo cargado en Gazebo con todos sus elementos: derrame (azul), tarima, cajas, Rescue Randy y la persona geométrica. El punto pequeño al frente es el Colmibot en `(-1, 0)`. Abajo a la derecha se ve el *real time factor* (~85 %).

![Escenario de prueba en Gazebo](docs/img/escenario_prueba_gazebo.png)

### Problemas, soluciones y limitaciones
- **Gazebo no encontraba los modelos y se cerraba**: el log mostraba *"Unable to find uri[model://pallet]"* y *"Unable to find uri[model://rescue_randy]"*, seguido de *"process has finished cleanly"*; `create` se quedaba repitiendo *"Requesting list of world names"* porque el mundo nunca terminó de cargar. Había dos causas:
  1. En `CMakeLists.txt`, la línea `install(DIRECTORY worlds/ models/ DESTINATION share/${PROJECT_NAME}/worlds)` copiaba el **contenido** de ambas carpetas (la diagonal final copia el contenido, no la carpeta) dentro de `share/robot_description/worlds/`, mezclando mundos y modelos.
  2. El launch solo agregaba a `GZ_SIM_RESOURCE_PATH` la carpeta `share/` (necesaria para las mallas del robot), así que Gazebo buscaba `share/pallet`, que no existe.

  **Solución:** instalar `worlds` y `models` como carpetas propias y agregar la carpeta de modelos a la ruta de búsqueda de Gazebo:
  ```cmake
  install(DIRECTORY urdf meshes launch rviz config worlds models
    DESTINATION share/${PROJECT_NAME})
  ```
  ```python
  AppendEnvironmentVariable("GZ_SIM_RESOURCE_PATH", os.path.join(pkg, "models")),
  ```
  Después se borraron las carpetas generadas (`rm -rf build install log`) y se recompiló, para que no quedara la copia vieja de los modelos dentro de `worlds/`.
- **Gazebo no abría y no mostraba ningún error**: la máquina virtual tenía solo 1.9 GB de RAM y estaba usando 1.4 GB de *swap* (disco usado como memoria de emergencia). El mundo, con las mallas y texturas de Rescue Randy, no cabía en memoria y Gazebo nunca llegó a cargarlo.
  **Solución:** apagar la VM y subir la memoria a 6 GB en VirtualBox (*Settings → System → Base Memory*), en una Mac de 16 GB.

**Limitaciones**
- Con render por software, la simulación corre a ~85 % del tiempo real (*real time factor*), por lo que un segundo simulado tarda un poco más que uno real.
- El derrame de líquido no tiene colisión: los sensores de distancia no lo detectan, solo la cámara podrá hacerlo.
- Las cajas son dinámicas (13.5–15 kg) y el robot pesa ~2.3 kg, por lo que un choque puede moverlas.


## Sensores en simulación
### Descripción breve
En esta actividad se agregan al gemelo digital los sensores reales del Colmibot para que Gazebo genere sus lecturas y las publique en ROS 2. Antes de simularlos fue necesario ubicar cada sensor en el modelo y corregir la orientación con la que el CAD exportó sus piezas.

### Sensores del Colmibot
Se simulan únicamente los sensores que existen en el hardware (restricción de la v1: no modificar el robot).

| Sensor | Modelo | Qué mide | Cómo se simula en Gazebo | Hipótesis |
|---|---|---|---|---|
| Cámara | Logitech C920 | Imagen a color | Sensor `camera` | H4 (ArUco), foto en cada punto de control |
| Distancia ×3 | ST VL53L1X (ToF) | Distancia a un obstáculo, 4 cm a 4 m, cono de 27° | Sensor `gpu_lidar` de pocos rayos | H3 (detenerse ante obstáculos) |
| IMU | Bosch BMI270 | Aceleración lineal y velocidad angular | Sensor `imu` | H1 (junto con los encoders) |
| Encoders ×2 | Pololu 37D | Giro de cada llanta | **Ya simulados:** el plugin DiffDrive publica `/odom` y JointStatePublisher publica `/joint_states` | H1 |

No se agregan sensores que el robot no tiene (por ejemplo, un lidar 2D), aunque facilitarían la navegación, para que la simulación sea fiel al hardware.

### Conceptos: malla, link, joint y frame
- **Malla** (*mesh*): archivo 3D (`.stl`, `.dae`) con la forma de una pieza, formada por triángulos. Solo es geometría: se dibuja y se usa para choques, pero no mide nada.
- **Link**: una pieza rígida del robot en el URDF. Puede tener `<visual>` (la malla), `<collision>` y `<inertial>` (masa). Todo link tiene un **frame**, incluso si no tiene malla.
- **Frame**: un origen con tres ejes. En RViz se dibujan como flechas: rojo = X, verde = Y, azul = Z. En ROS el robot usa X hacia adelante, Y a la izquierda y Z hacia arriba (REP 103).
- **Joint**: la unión entre dos links (padre e hijo). Indica dónde queda el hijo respecto al padre (`<origin xyz rpy>`) y cómo se mueve: `fixed` (atornillado), `continuous` (gira sin límite, como las llantas), `revolute` (gira con límites) o `prismatic` (se desliza).
- **Árbol de TF**: al encadenar los joints desde `base_link` se obtiene la posición de cada pieza respecto al robot.

Links y joints existen tanto en URDF (formato de ROS) como en SDF (formato de Gazebo). Gazebo convierte el URDF a SDF al crear el robot y, en esa conversión, junta en un solo cuerpo todos los links unidos por joints `fixed` (*fixed joint lumping*), conservando la posición de los sensores. Los links sin `<inertial>` se descartan, por lo que los links de sensores llevan una masa simbólica.

### Ubicación de los sensores
#### El problema: los ejes del CAD
En Gazebo, un sensor de distancia o una cámara **mide hacia el eje +X de su link**. sw2robot exportó cada pieza con el sistema de coordenadas con el que se dibujó en SolidWorks, no con la convención de ROS. Por ejemplo, para el ToF central:

```
ros2 run tf2_ros tf2_echo base_link CLM_VL53L1XV2_1

Translation: [0.095, 0.003, 0.076]
Matrix:                X_sensor  Y_sensor  Z_sensor
            x robot     0.000    -0.000    -1.000    0.095
            y robot    -0.000    -1.000     0.000    0.003
            z robot    -1.000     0.000    -0.000    0.076
```

Las tres primeras columnas de la matriz indican hacia dónde apunta cada eje del sensor visto desde el robot: su **X apunta hacia abajo** y su Z hacia atrás (la cara del sensor mira hacia -Z, es decir, al frente). Si el sensor de Gazebo se pegara directamente a esta pieza, mediría el piso.

> El RPY que imprime `tf2_echo` (125.8°, 90°, -54.2°) no es útil aquí: con un *pitch* de 90° el *roll* y el *yaw* se vuelven ambiguos (*gimbal lock*). La matriz es la forma confiable de leer la orientación.

#### Medición
Con el robot cargado en RViz (`display.launch.py`), se midió la posición y orientación de cada pieza respecto a `base_link`:
```
ros2 run tf2_ros tf2_echo base_link <nombre_del_link>
```
Los nombres de los links se obtienen del URDF (`grep -o '<link name="[^"]*"' urdf/robot_description.urdf`) y siguen el patrón `CLM_<pieza>_<copia>`. El número de copia no indica el lado; el signo de `y` sí (positivo = izquierda). Para la cámara se usó el vidrio de la lente (`Logitech_C920Glass`), cuyo eje Z sale de la lente.

El ángulo de cada sensor se calculó con la dirección de su cara: `atan2(y, x)` para el giro horizontal y `atan2(-z, x)` para la inclinación de la cámara.

![Ubicación de los sensores sobre las mallas del CAD](docs/img/colmibot_sensores.png)

#### Resultados
| Link nuevo | Pieza del CAD | `xyz` (m) | `rpy` (rad) | Orientación |
|---|---|---|---|---|
| `tof_center_link` | `CLM_VL53L1XV2_1` | 0.095 0.003 0.076 | 0 0 0 | Al frente |
| `tof_left_link` | `CLM_VL53L1XV2_2` | 0.081 0.050 0.075 | 0 0 0.5236 | 30° a la izquierda |
| `tof_right_link` | `CLM_VL53L1XV2_3` | 0.083 -0.045 0.076 | 0 0 -0.5236 | 30° a la derecha |
| `imu_link` | `CLM_IMU_BMI270_1` | 0.059 0.001 0.055 | 0 0 0 | Alineada con el robot |
| `camera_link` | `CLM_LogitechC920Montaj_1__Logitech_C920Glass_1` | 0.053 0.000 0.138 | 0 0.1066 0 | 6° hacia abajo |

Observaciones:
- **ToF en abanico:** los sensores laterales están girados exactamente ±30° (en el CAD, `0.5235987756` rad). Con 27° de apertura cada uno, los tres cubren unos 87° al frente.
- **Altura de los ToF (~7.5 cm):** un obstáculo más bajo puede pasar por debajo de los rayos. El derrame de líquido no tiene altura, así que solo la cámara podría detectarlo.
- **Cámara inclinada 6° hacia abajo** (*pitch* positivo baja la nariz según la regla de la mano derecha): a 13.8 cm de altura le permite ver más piso, donde estarán los obstáculos y los marcadores ArUco.
- **IMU girada −90° en yaw** en el CAD (su X apunta a la derecha del robot). En la simulación se alinea con el robot, que es lo que esperan los paquetes de ROS; en el hardware real habrá que rotar las lecturas en el firmware o declarar el joint con `rpy="0 0 -1.5708"`.
- **Pequeña asimetría** (±0.5 cm) entre los ToF laterales: se usan los valores reales del CAD, no los ideales.

### Links de referencia para los sensores
En lugar de modificar las piezas del CAD (que se siguen usando para dibujar el robot), se agrega **un link vacío por sensor**, como una "bandera" con la orientación correcta: misma posición que la pieza real, sin malla, con X apuntando hacia donde mide el sensor, y unido a `base_link` con un joint `fixed`.

```xml
<link name="tof_center_link">
  <inertial>   <!-- masa simbólica para que Gazebo no descarte el link -->
    <mass value="0.001"/>
    <inertia ixx="1e-7" ixy="0" ixz="0" iyy="1e-7" iyz="0" izz="1e-7"/>
  </inertial>
</link>
<joint name="tof_center_link_joint" type="fixed">
  <parent link="base_link"/>
  <child link="tof_center_link"/>
  <origin xyz="0.095 0.003 0.076" rpy="0 0 0"/>
</joint>
```

El robot se ve igual en RViz y en Gazebo; solo se agregan frames invisibles a los que después se les "pega" cada sensor de Gazebo (`<gazebo reference="tof_center_link">`).

### Sensor 1: IMU (BMI270) ✅
#### Hitos
- [x] Link de referencia `imu_link` en la posición real del chip, alineado con el robot.
- [x] Sensor `imu` de Gazebo a 100 Hz con ruido gaussiano.
- [x] Sistema `gz-sim-imu-system` que calcula la IMU en cada paso de la simulación.
- [x] Puente `/imu` de Gazebo a ROS 2 (`sensor_msgs/msg/Imu`).
- [x] Verificado: gravedad en z (~9.8 m/s²), giro en `angular_velocity.z` y respuesta a la aceleración en x.

Se empezó por la IMU porque **no necesita render** (Gazebo la calcula con la física, no dibujando la escena). En una VM sin tarjeta gráfica es el sensor con menos riesgo, y permite validar toda la cadena antes de pasar a la cámara y los ToF, que sí dependen del render.

#### Cómo llega un sensor de Gazebo a ROS 2
Todos los sensores siguen la misma cadena; si la IMU funciona, la mitad del camino está validada para los demás.
```
link + joint    →  <sensor> de Gazebo  →  plugin (system)   →  ros_gz_bridge  →  tópico de ROS 2
(imu_link)         (declara el sensor)     (lo calcula)         (traduce)          (/imu)
```

#### Modificaciones
**1. `urdf/robot_description.urdf`**, al final, antes de `</robot>`:
```xml
<!-- ================= SENSORES ================= -->

<!-- IMU BMI270: alineada con el robot (el chip real está girado -90° en yaw) -->
<link name="imu_link">
  <inertial>
    <mass value="0.001" />
    <inertia ixx="1e-7" ixy="0" ixz="0" iyy="1e-7" iyz="0" izz="1e-7" />
  </inertial>
</link>
<joint name="imu_link_joint" type="fixed">
  <parent link="base_link" />
  <child link="imu_link" />
  <origin xyz="0.059 0.001 0.055" rpy="0 0 0" />
</joint>

<gazebo reference="imu_link">
  <sensor name="imu" type="imu">
    <topic>/imu</topic>
    <gz_frame_id>imu_link</gz_frame_id>
    <update_rate>100</update_rate>
    <always_on>true</always_on>
    <imu>
      <angular_velocity>
        <x><noise type="gaussian"><mean>0</mean><stddev>0.0002</stddev></noise></x>
        <y><noise type="gaussian"><mean>0</mean><stddev>0.0002</stddev></noise></y>
        <z><noise type="gaussian"><mean>0</mean><stddev>0.0002</stddev></noise></z>
      </angular_velocity>
      <linear_acceleration>
        <x><noise type="gaussian"><mean>0</mean><stddev>0.017</stddev></noise></x>
        <y><noise type="gaussian"><mean>0</mean><stddev>0.017</stddev></noise></y>
        <z><noise type="gaussian"><mean>0</mean><stddev>0.017</stddev></noise></z>
      </linear_acceleration>
    </imu>
  </sensor>
</gazebo>

<gazebo>
  <plugin filename="gz-sim-imu-system" name="gz::sim::systems::Imu" />
</gazebo>
```

| Elemento | Para qué |
|---|---|
| `<link>` + `<joint>` | La "bandera" en la posición medida con `tf2_echo`, con masa simbólica para que Gazebo no la descarte. |
| `reference="imu_link"` | Pega el sensor a esa bandera. |
| `<topic>` | Tópico **de Gazebo** donde publica. |
| `<gz_frame_id>` | `frame_id` de los mensajes. Sin él, Gazebo usaría `colmibot/base_link/imu` y RViz no lo encontraría en el árbol de TF. |
| `<update_rate>` | 100 lecturas por segundo de simulación. |
| `<noise>` | Ruido gaussiano, del orden del BMI270, para que los algoritmos no se acostumbren a datos perfectos. |
| `gz-sim-imu-system` | El *system* que calcula la IMU. Sin él, el sensor existe pero nunca publica. |

**2. `config/gz_bridge.yaml`**, al final:
```yaml
- ros_topic_name: "/imu"
  gz_topic_name: "/imu"
  ros_type_name: "sensor_msgs/msg/Imu"
  gz_type_name: "gz.msgs.IMU"
  direction: GZ_TO_ROS
```
Cada bloque de la lista empieza con `- ` y las demás líneas llevan 2 espacios. Las direcciones válidas son exactamente `GZ_TO_ROS`, `ROS_TO_GZ` y `BIDIRECTIONAL`.

#### Cómo replicarlo
Requisitos: VM con al menos 6 GB de RAM, ROS 2 Jazzy y Gazebo Harmonic.

1. Bajar los cambios y compilar desde cero:
   ```bash
   cd ~/Documents/colmibot_ws
   git pull
   rm -rf build install log
   source /opt/ros/jazzy/setup.bash
   colcon build --symlink-install
   source install/setup.bash
   ```
2. Instalar las herramientas de prueba (una sola vez):
   ```bash
   sudo apt install ros-jazzy-rqt-plot ros-jazzy-teleop-twist-keyboard
   ```
3. Lanzar la simulación (terminal 1):
   ```bash
   export LIBGL_ALWAYS_SOFTWARE=1
   ros2 launch robot_description gazebo_worP.launch.py 2>&1 | tee ~/log_imu.txt
   ```
4. Verificar en otra terminal (recordar `source install/setup.bash` en cada terminal nueva). Primero del lado de Gazebo y después del de ROS, para saber en qué parte de la cadena está el problema si algo falla:

   | Paso | Comando | Resultado esperado |
   |---|---|---|
   | El sensor existe en Gazebo | `gz topic -l \| grep imu` | `/imu` |
   | El sensor calcula | `gz topic -e -t /imu -n 1` | Un mensaje con `frame_id: imu_link` |
   | El puente lo creó | `grep "Creating.*imu" ~/log_imu.txt` | `Creating GZ->ROS Bridge: [/imu ...]` |
   | Llega a ROS | `ros2 topic hz /imu` | ~100 Hz × *real time factor* |
   | Errores | `grep -E "ERROR\|WARN" ~/log_imu.txt` | Ninguno del puente |

5. Ver la IMU en movimiento:
   ```bash
   # terminal 2
   ros2 run rqt_plot rqt_plot /imu/angular_velocity/z /imu/linear_acceleration/x
   # terminal 3
   ros2 run teleop_twist_keyboard teleop_twist_keyboard
   ```
   | Acción (teleop) | Qué debe pasar |
   |---|---|
   | Robot quieto | `linear_acceleration.z` ≈ 9.8; lo demás ≈ 0 |
   | `j` (girar a la izquierda) | `angular_velocity.z` ≈ +1 rad/s |
   | `l` (girar a la derecha) | `angular_velocity.z` ≈ −1 rad/s |
   | `i` (arrancar) / `k` (frenar) | Pico positivo / negativo en `linear_acceleration.x` |

#### Resultados
Con el robot quieto, `gz topic -e -t /imu -n 1` mostró:

| Campo | Valor | Interpretación |
|---|---|---|
| `frame_id` | `imu_link` | Lo asigna `<gz_frame_id>` |
| `entity_name` | `colmibot::base_link::imu` | *Fixed joint lumping*: Gazebo fusionó `imu_link` con `base_link` y reubicó el sensor conservando su posición |
| `orientation` | x≈0, y≈0, z≈0, w≈1 | Sin rotación: el robot está derecho |
| `angular_velocity` | ~10⁻⁴ rad/s | Solo ruido, del orden del `stddev` de 0.0002 |
| `linear_acceleration.z` | **9.789 m/s²** | La gravedad: el acelerómetro mide la fuerza que siente (el piso empujando hacia arriba), no el movimiento. En caída libre marcaría 0 |
| `linear_acceleration` x, y | ~±0.008 | Ruido |
| Covarianzas | 4e-08 y 0.000289 | Son stddev² (0.0002² y 0.017²). Los filtros como el EKF las usan para saber cuánto confiar en el sensor |

`ros2 topic hz /imu` midió **~49 Hz**. La IMU publica a 100 Hz **de simulación**, pero la simulación corría a ~50 % del tiempo real en la VM; los mensajes llevan el tiempo de simulación, así que los nodos con `use_sim_time` ven 100 Hz.

![IMU en rqt_plot](docs/img/imu_rqt_plot.png)

#### Problemas, soluciones y limitaciones
- **El puente no creaba `/imu` y no mostraba ningún error en pantalla**: `ros2 topic echo /imu` respondía *"Could not determine the type for the passed topic"*, aunque `gz topic` sí mostraba los datos. Había dos causas:
  1. En el YAML decía `direction: GZ_TO_ROSS` (una S de más). El puente descarta las entradas inválidas y sigue con las demás; el error solo aparecía en el log: *"Could not parse entry: invalid direction [GZ_TO_ROSS]"*.
  2. La copia de `gz_bridge.yaml` en `install/` era vieja: no era un *symlink* (en algún momento se compiló sin `--symlink-install`), así que no tomaba los cambios de `src/`.

  **Solución:** corregir la dirección, recompilar con `colcon build --symlink-install` y reiniciar el launch. Para diagnosticar: `grep -E "ERROR|WARN"` en el log, y `ls -l install/.../gz_bridge.yaml` (si no hay flecha `->`, es una copia).
- **Los cambios en archivos de configuración no se aplicaban**: los nodos leen el URDF, el YAML y el launch **solo al arrancar**. `--symlink-install` evita recompilar al editar archivos existentes, pero siempre hay que reiniciar el launch. Sí hay que recompilar al agregar archivos o carpetas nuevas o al cambiar `CMakeLists.txt`, `setup.py` o `package.xml`.
- **Gazebo se trabó al primer lanzamiento**: con suficiente RAM, se resolvió volviendo a lanzar (la primera carga genera caché de mallas y texturas).
- **`pgrep -a gz` no encontraba Gazebo**: `gz` es un script de Ruby, por lo que el proceso se llama `ruby`. Usar `pgrep -af "gz sim"`.
- **`ros2 run rqt_plot /imu/...` respondía "No executable found"**: `ros2 run` necesita paquete **y** ejecutable: `ros2 run rqt_plot rqt_plot ...`.
- **`ros2 topic echo` pasa demasiado rápido para leerlo**: usar `rqt_plot`, o filtrar un campo y una de cada N líneas: `PYTHONUNBUFFERED=1 ros2 topic echo /imu --field angular_velocity.z | grep -v -- "---" | awk 'NR % 25 == 0'`.

**Limitaciones**
- **Vibración en la simulación**: `linear_acceleration.x` oscila ±5 m/s², mucho más que el ruido configurado. Proviene del contacto con el piso de las ruedas locas (fijas, sin fricción) y de las colisiones con las mallas del CAD. Mejora pendiente: usar esferas simples como colisión de las ruedas locas.
- **Orientación ideal**: Gazebo publica la orientación real del robot. El BMI270 real no la entrega: hay que estimarla integrando el giroscopio y el acelerómetro con un filtro.
- **IMU girada en el hardware**: en el CAD el chip está girado −90° en yaw. En la simulación se alineó con el robot; en el robot real habrá que rotar las lecturas en el firmware o declarar el joint con `rpy="0 0 -1.5708"`.
- **Frecuencia en tiempo real limitada por la VM** (~49 Hz medidos en lugar de 100).

### Sensor 2: ToF VL53L1X ×3 ✅
#### Hitos
- [x] Links de referencia `tof_center_link`, `tof_left_link` y `tof_right_link` en la posición real de cada sensor, con X apuntando hacia donde mide (0°, +30° y −30°).
- [x] Un sensor `gpu_lidar` por ToF: 9 rayos en 27°, rango de 4 cm a 4 m, ruido gaussiano y 20 Hz.
- [x] Motor de render del mundo cambiado de `ogre` a `ogre2` (con `ogre`, Gazebo se cerraba en el primer render del sensor).
- [x] Puentes `/tof/center/scan`, `/tof/left/scan` y `/tof/right/scan` de Gazebo a ROS 2 (`sensor_msgs/msg/LaserScan`).
- [x] Verificado: las distancias coinciden con la geometría del escenario y bajan al acercar el robot; los tres scans se ven en RViz sobre los objetos correctos.
- [x] Verificado junto con la cámara (Sensor 3): con `ogre2`, los cuatro sensores de render (cámara y 3 ToF) funcionan a la vez.

#### Por qué un `gpu_lidar`
Gazebo no tiene un sensor "ToF", así que se usa el que mide lo mismo. El VL53L1X emite un pulso infrarrojo y mide cuánto tarda en regresar (*time of flight*: distancia = velocidad de la luz × tiempo / 2). Un lidar hace exactamente eso, pero en muchas direcciones; en el fondo, un lidar es un ToF que barre. El `gpu_lidar` de Gazebo no simula luz ni tiempos: lanza rayos geométricos desde el link y devuelve la distancia al primer objeto que tocan. Para parecerse al VL53L1X se "encoge":

| | Lidar típico | ToF simulado |
|---|---|---|
| Apertura | 360° | 27° (±0.2356 rad) |
| Rayos | Cientos | 9 |
| Rango | 10–30 m | 0.04–4.0 m |

*gpu* significa que Gazebo calcula los rayos **dibujando la escena** desde el sensor y leyendo la profundidad de cada píxel. Por eso, a diferencia de la IMU, necesita el sistema de render (`gz-sim-sensors-system`, declarado en el mundo). En la VM ese "GPU" es en realidad la CPU (`LIBGL_ALWAYS_SOFTWARE=1`).

Alternativas descartadas:
- **Lidar por CPU (`type="lidar"`)**: no necesitaría render, pero Gazebo Harmonic no lo soporta (*"Sensor type LIDAR not supported yet"*); llegó en Gazebo Sim 10 (Jetty).
- **Cámara de profundidad de pocos píxeles**: se parece más al cono real, pero también usa render y entrega una imagen que habría que convertir.
- **`gpu_lidar` con varias filas**: aproxima mejor el cono, pero `LaserScan` es 2D y se perderían las filas extra.

#### Cómo funcionan los rayos
En cada lectura (20 por segundo de simulación), cada sensor lanza **9 rayos al mismo tiempo** en direcciones fijas, repartidas de forma pareja en sus 27°: uno cada 27° / 8 = **3.375°**. Cada rayo reporta por separado la distancia a lo primero que toca, o `inf` si no hay nada dentro de 4 m. Los ángulos son relativos al eje X del sensor; el giro de cada sensor lo da el `rpy` de su joint.

| Rayo | Respecto al sensor | Izquierdo (respecto al robot) | Central | Derecho |
|---|---|---|---|---|
| 0 | −13.5° | +16.5° | −13.5° | −43.5° |
| 4 | 0° | **+30°** | **0°** | **−30°** |
| 8 | +13.5° | +43.5° | +13.5° | −16.5° |

Juntos cubren de −43.5° a +43.5° (87° al frente). Los rayos son líneas, no conos, y forman un abanico plano a ~7.5 cm del piso.

![Abanico de los 3 ToF y lecturas en el escenario](docs/img/colmibot_tof_rayos.png)

#### Modificaciones
**1. `urdf/robot_description.urdf`**, al final, después del bloque de la cámara (Sensor 3) y antes de `</robot>`. Bloque del ToF central:
```xml
<!-- ToF central VL53L1X: mira al frente -->
<link name="tof_center_link">
  <inertial>
    <mass value="0.001" />
    <inertia ixx="1e-7" ixy="0" ixz="0" iyy="1e-7" iyz="0" izz="1e-7" />
  </inertial>
</link>
<joint name="tof_center_link_joint" type="fixed">
  <parent link="base_link" />
  <child link="tof_center_link" />
  <origin xyz="0.095 0.003 0.076" rpy="0 0 0" />
</joint>

<gazebo reference="tof_center_link">
  <sensor name="tof_center" type="gpu_lidar">
    <topic>/tof/center/scan</topic>
    <gz_frame_id>tof_center_link</gz_frame_id>
    <update_rate>20</update_rate>
    <always_on>true</always_on>
    <visualize>true</visualize>
    <lidar>
      <scan>
        <horizontal>
          <samples>9</samples>
          <resolution>1</resolution>
          <min_angle>-0.2356</min_angle>
          <max_angle>0.2356</max_angle>
        </horizontal>
        <vertical>
          <samples>1</samples>
          <resolution>1</resolution>
          <min_angle>0</min_angle>
          <max_angle>0</max_angle>
        </vertical>
      </scan>
      <range>
        <min>0.04</min>
        <max>4.0</max>
        <resolution>0.001</resolution>
      </range>
      <noise>
        <type>gaussian</type>
        <mean>0</mean>
        <stddev>0.005</stddev>
      </noise>
    </lidar>
  </sensor>
</gazebo>
```
Los bloques del izquierdo y el derecho son iguales; solo cambian el nombre (link, sensor y `gz_frame_id`), el `<origin>` y el `<topic>`:

| Sensor | Link | `<origin>` | `<topic>` |
|---|---|---|---|
| Central | `tof_center_link` | `xyz="0.095 0.003 0.076" rpy="0 0 0"` | `/tof/center/scan` |
| Izquierdo | `tof_left_link` | `xyz="0.081 0.050 0.075" rpy="0 0 0.5236"` | `/tof/left/scan` |
| Derecho | `tof_right_link` | `xyz="0.083 -0.045 0.076" rpy="0 0 -0.5236"` | `/tof/right/scan` |

| Elemento | Para qué |
|---|---|
| `type="gpu_lidar"` | Sensor de rayos calculado con render. |
| `<horizontal>` | 9 rayos entre −13.5° y +13.5°: los 27° de apertura del VL53L1X. Relativos al link, por eso no cambian entre sensores. |
| `<vertical>` | Una sola fila: abanico plano, que es lo que espera `LaserScan`. |
| `<range>` | 4 cm a 4 m, el rango del VL53L1X. Fuera de eso el rayo devuelve `inf` (o `-inf` si está demasiado cerca). |
| `<noise>` | ±5 mm de ruido gaussiano por lectura. |
| `<update_rate>` | 20 Hz. El VL53L1X real llega a ~50 Hz; se usa 20 porque cada lectura es un render y la VM no tiene GPU. |
| `<visualize>` | Permite dibujar los rayos en la GUI de Gazebo. |
| `<topic>`, `<gz_frame_id>` | Igual que en la IMU: tópico de Gazebo y `frame_id` que RViz encuentra en el árbol de TF. |

No se agrega ningún plugin al URDF: el sistema que atiende a los sensores de render (`gz-sim-sensors-system`) ya está en el mundo.

**2. `worlds/prueba.sdf`**, línea 14, motor de render de los sensores:
```xml
<plugin name='gz::sim::systems::Sensors' filename='gz-sim-sensors-system'>
  <render_engine>ogre2</render_engine>   <!-- antes: ogre -->
</plugin>
```
Ver *Problemas* más abajo. Este cambio también aplica a la cámara, que es otro sensor de render: con `ogre2`, `gz topic -e -t /camera/image_raw -n 1 | grep -v "^data"` muestra la imagen de 640×480 sin que Gazebo se cierre.

**3. `config/gz_bridge.yaml`**, al final, después de `/camera/camera_info`:
```yaml
- ros_topic_name: "/tof/center/scan"
  gz_topic_name: "/tof/center/scan"
  ros_type_name: "sensor_msgs/msg/LaserScan"
  gz_type_name: "gz.msgs.LaserScan"
  direction: GZ_TO_ROS
- ros_topic_name: "/tof/left/scan"
  gz_topic_name: "/tof/left/scan"
  ros_type_name: "sensor_msgs/msg/LaserScan"
  gz_type_name: "gz.msgs.LaserScan"
  direction: GZ_TO_ROS
- ros_topic_name: "/tof/right/scan"
  gz_topic_name: "/tof/right/scan"
  ros_type_name: "sensor_msgs/msg/LaserScan"
  gz_type_name: "gz.msgs.LaserScan"
  direction: GZ_TO_ROS
```

#### Cómo replicarlo
Requisitos: los mismos que la IMU (VM con al menos 6 GB de RAM, ROS 2 Jazzy, Gazebo Harmonic, `teleop_twist_keyboard`).

1. Bajar los cambios, compilar y lanzar la simulación (terminal 1):
   ```bash
   cd ~/Documents/colmibot_ws
   git pull
   colcon build --symlink-install
   source install/setup.bash
   export LIBGL_ALWAYS_SOFTWARE=1
   ros2 launch robot_description gazebo_worP.launch.py 2>&1 | tee ~/log_tof.txt
   ```
2. Verificar en otra terminal, primero del lado de Gazebo y después del de ROS, sin mover el robot:

   | Paso | Comando | Resultado esperado |
   |---|---|---|
   | Los sensores existen en Gazebo | `gz topic -l \| grep -E "scan$\|camera"` | `/tof/center/scan`, `/tof/left/scan`, `/tof/right/scan` y los de la cámara |
   | El sensor calcula | `gz topic -e -t /tof/center/scan -n 1 \| grep ranges` | 9 distancias de ~1.75–1.81 m |
   | El puente los creó | `grep "Creating.*tof" ~/log_tof.txt` | 3 líneas `Creating GZ->ROS Bridge: [/tof/...]` |
   | Llegan a ROS | `ros2 topic echo /tof/left/scan --once` | `frame_id: tof_left_link`, algunos rayos en `.inf` |
   | Frecuencia | `ros2 topic hz /tof/center/scan` | ~20 Hz × *real time factor* |

   `gz topic` muestra los tópicos de Gazebo (antes del puente) y `ros2 topic`, los de ROS 2 (después del puente). Si `gz topic` muestra datos pero `ros2 topic` no, el problema está en el puente.
3. Ver los scans en RViz (terminal 2):
   ```bash
   ros2 run rviz2 rviz2 --ros-args -p use_sim_time:=true
   ```
   - **Fixed Frame**: `odom`.
   - **Add → RobotModel**, con *Description Topic* = `/robot_description`.
   - **Add → By topic** → `/tof/center/scan`, `/tof/left/scan` y `/tof/right/scan` (LaserScan). Conviene *Size (m)* = `0.05` y *Style* = `Spheres`.
   - Verificar abajo, en el panel *Time*, que `ROS Time` sea el tiempo de Gazebo (un número chico) y no igual a `Wall Time`.
4. Probar la respuesta al movimiento (terminal 3):
   ```bash
   ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args -p speed:=0.1 -p turn:=0.5
   ```
   Avanzar con `i` y detener con `k`, revisar cuánto se movió con `ros2 topic echo /odom --once | grep -A3 position` y volver a leer el ToF central. Ojo: `/odom` empieza en 0 (mide desde donde apareció el robot), no en x = −1.

#### Resultados
**Qué contiene cada mensaje.** Lo que imprime `gz topic -e -t /tof/center/scan -n 1` es un `gz.msgs.LaserScan`; el puente lo traduce a `sensor_msgs/msg/LaserScan`:

| Campo (Gazebo → ROS 2) | Valor | Significado |
|---|---|---|
| `header.stamp` | p. ej. 23.364 s | Tiempo **de simulación** de la lectura |
| `frame_id` | `tof_center_link` | Desde qué frame se midió. Lo asigna `<gz_frame_id>`; RViz lo usa para ubicar los puntos |
| `world_pose` → (no existe en ROS) | 0.095 0.003 0.076 | La pose del sensor respecto al robot (igual al `<origin>`). ROS la obtiene del árbol de TF |
| `angle_min` / `angle_max` | ±0.2356 | Primer y último rayo: −13.5° (derecha) a +13.5° (izquierda) |
| `angle_step` → `angle_increment` | 0.0589 | 3.375° entre rayos |
| `range_min` / `range_max` | 0.04 / 4 | Rango válido en metros |
| `count` → (no existe en ROS) | 9 | En ROS se deduce del largo de `ranges` |
| `ranges` | 9 valores | Distancia en metros al primer objeto que toca cada rayo; `ranges[i]` corresponde al ángulo `angle_min + i·angle_increment`. Sin choque: `inf` (en ROS se imprime `.inf`) |
| `intensities` | 0 | Gazebo no simula la intensidad del rebote |
| — → `time_increment`, `scan_time` | 0 | Importan en lidares que giran; aquí todos los rayos son simultáneos |

En ROS, los ángulos aparecen como `0.23559999465942383`: `LaserScan` guarda los números en `float32` (~7 dígitos de precisión), no es un error.

**ToF central, robot en la posición inicial.** El sensor queda en x = −1.0 + 0.095 = −0.905 y la cara frontal de las cajas en x = 1.0 − 0.15 = 0.85, así que se esperaba 1.755 m al frente. Como las caras de las tres cajas están en el mismo plano, los rayos inclinados recorren más distancia hasta la misma "pared": d = 1.755 / cos θ.

| Rayo | Ángulo | Esperado (m) | Medido (m) |
|---|---|---|---|
| 0 / 8 | ∓13.5° | 1.805 | 1.799 / 1.805 |
| 1 / 7 | ∓10.1° | 1.782 | 1.789 / 1.787 |
| 2 / 6 | ∓6.75° | 1.767 | 1.779 / 1.768 |
| 3 / 5 | ∓3.4° | 1.758 | 1.755 / 1.754 |
| 4 | 0° | 1.755 | 1.764 |

**ToF central tras avanzar 0.745 m** (medido en `/odom`): se esperaba 1.755 − 0.745 ≈ 1.01 m y se midió **1.019 m**; las orillas dieron 1.053 y 1.057 m (esperado 1.039). La diferencia entre orilla y centro bajó de ~4 a ~3.5 cm porque es proporcional a la distancia: d·(1/cos θ − 1). En las dos lecturas hubo un desfase de ~9 mm con el mismo signo (no es ruido, que cambia de signo): las cajas y el robot se asientan un poco al caer. Para decidir si frenar, 1 cm es irrelevante.

**Un rayo que se coló entre dos cajas.** En esa segunda lectura, el rayo 7 marcó **1.115 m**, casi 10 cm más que sus vecinos. A ~1 m, ese rayo (+10.1°) cae en y ≈ 0.003 + 1.01 · tan 10.1° ≈ 0.18 m, justo en el hueco de 3 cm entre `box_2` (termina en y = 0.17) y `box_3` (empieza en y = 0.20). Pasa por el hueco y choca más adentro, contra el costado de `box_3`: (1.01 + 0.095) / cos 10.1° ≈ 1.12 m. A 1.76 m no ocurría porque ese rayo caía en y ≈ 0.31, en plena cara de `box_3`.

**ToF laterales, robot en la posición inicial:**

| Sensor | Rayos que chocan | Distancias (m) | Con qué | Rayos en `inf` |
|---|---|---|---|---|
| Izquierdo (+30°) | 5, 7 y 8 | 2.86, 2.44, 3.30 | Tarima en (1.0, 2.0). Los rayos 5 y 7 pegan en su borde frontal (y ≈ 1.62); el 8 entra por una abertura y choca más adentro | 0–4 (pasan entre las cajas y la tarima) y 6 (entra por una abertura de la tarima) |
| Derecho (−30°) | 1, 2 y 3 | 2.50, 2.24, 2.36 | Piernas de Rescue Randy en (1.0, −1.55); a ~7.5 cm de altura solo cuentan las piernas | 0 y 4–8 |

Antes de medir se predijo que Randy (a ~38° a la derecha, ~2.4 m) caería en los rayos 1 y 2 del derecho; salió en el 1, 2 y 3 porque tiene ancho.

**Frecuencia:** `ros2 topic hz` midió **~14–15 Hz** en los tres tópicos. Publican a 20 Hz de simulación y `hz` mide con el reloj real; 14.8 / 20 ≈ 0.74 equivale al *real time factor* de ese momento. Los tres comparten la frecuencia porque se calculan en el mismo ciclo de render. El tiempo entre mensajes varió de 0.056 a 0.13 s (la VM reparte la CPU entre física, render y los demás procesos). A 0.1 m/s, el robot avanza unos 7 mm entre lecturas: suficiente para frenar a tiempo.

**RViz:** de los 27 rayos, se dibujan los **15** que chocaron (los `inf` no se dibujan), en tres grupos: 3 a la izquierda (tarima), 9 en línea recta al centro (la "pared" de cajas) y 3 a la derecha (Randy). Es el mismo patrón que se calculó a partir de `gz topic`, ahora armado solo con el `LaserScan`, el `frame_id` y el árbol de TF: confirma que la cadena completa (sensor → puente → TF → visualización) funciona.

![Los 3 ToF en RViz](docs/img/tof_rviz.png)

Con la cámara y los 3 ToF activos, RViz corre a **~7 fps** en la VM: todo el render (Gazebo, sus sensores y RViz) lo hace la CPU.

**Para el paro por obstáculo (H3).** El VL53L1X real entrega **un solo número** por sensor; el simulado entrega 9. Si se toma el **mínimo** de los 9 rayos, los huecos no engañan al robot: entre las cajas, el mínimo seguía siendo ~1.02 m aunque un rayo marcara 1.115; en la tarima, 2.44 m aunque otros rayos dieran `inf`. Con eso, cada grupo de RViz se reduce a 1.76 m (centro), 2.44 m (izquierdo) y 2.24 m (derecho). Ese será el siguiente nodo: convertir cada `LaserScan` en un `sensor_msgs/Range`, el mismo tipo de dato que mandará el ESP32 real. Al filtrar, hay que respetar la convención de ROS (REP 117): `+inf` significa "nada dentro del rango" y se ignora solo al tomar el mínimo; `-inf` significa "algo más cerca que 4 cm" y debe tratarse como obstáculo, no descartarse como lectura inválida.

#### Problemas, soluciones y limitaciones
- **Gazebo se cerraba en cuanto se leía el sensor** (`gz topic -e -t /tof/center/scan`). Los sensores de render son "perezosos": solo dibujan cuando alguien se suscribe a su tópico, así que el cierre ocurrió en el **primer render**. El *backtrace* del log mostró `__assert_fail` → `abort` dentro de `libOgreMain.so.1.9.0` (`Ogre::OctreeNode::_updateBounds`) y terminaba en `Aborted`: una verificación interna de **Ogre 1.9** fallaba. No era falta de RAM (eso se ve como `Killed` o `exit code -9`). El mundo pedía `<render_engine>ogre</render_engine>`, Ogre 1.9, un consejo común para VMs sin GPU; ese motor falla con render por software en ARM (la VM corre en una Mac M2). La GUI no se caía porque usa ogre2, y hasta ahora ningún sensor había usado el render del servidor (la IMU no renderiza).
  **Solución:** `<render_engine>ogre2</render_engine>` en `prueba.sdf`. Con ogre2 los sensores funcionan y además la escena de Gazebo se ve mejor. Para diagnosticar: si Gazebo se cae al hacer `gz topic -e` de un sensor de render, el problema es el render; leer el *backtrace*: `Aborted` con Ogre = motor de render; `Killed`/`-9` = RAM.
- **`ros2 topic echo /tof/center/scan` respondía "Could not determine the type for the passed topic"**: el launch no se había reiniciado después de editar `gz_bridge.yaml`, y el puente solo lee el YAML al arrancar.
- **RViz no mostraba los scans**, por tres causas sucesivas:
  1. *Fixed Frame* en `map`, que nadie publica en esta simulación (*"Frame [map] does not exist"*). **Solución:** `odom`. RViz lo vuelve a poner en `map` cada vez que se abre sin un archivo de configuración.
  2. RViz usaba el reloj real: `ROS Time` era igual a `Wall Time`. La causa fue un typo, `use_sime_time`. ROS acepta cualquier nombre de parámetro sin avisar, así que creó uno que nadie usa. **Solución:** `--ros-args -p use_sim_time:=true` y comprobar en el panel *Time* que `ROS Time` sea el tiempo de Gazebo.
  3. *RobotModel* sin *Description Topic* (se pierde al reabrir RViz). **Solución:** `/robot_description`.
- **Dos simulaciones a la vez.** Una terminal olvidada con otro launch provocó `Moved backwards in time, re-publishing joint transforms!` (dos Gazebo publicando su propio `/clock`) y que el robot apareciera con un URDF viejo (el `create` tomó el `/robot_description` del `robot_state_publisher` anterior). Se notó porque los avisos `gz_frame_id` listaban sensores que el URDF actual no tenía.
  **Solución:** cerrar todo y, antes de lanzar, comprobar que `pgrep -af "gz sim"` y `ros2 node list` salgan vacíos.
- **Avisos que no son problema:**
  - `gz_frame_id ... not defined in SDF. Copying[gz_frame_id] as children of [sensor]`: el estándar SDF no define esa etiqueta, pero los sensores de Gazebo sí la leen (ya salía con la IMU).
  - El mismo aviso dice `link[@name="base_link"]/sensor[@name="tof_center"]`: por el *fixed joint lumping*, Gazebo movió el sensor a `base_link` conservando su pose; `gz_frame_id` mantiene `tof_center_link` en los mensajes.
  - `libEGL warning ... software rendering`, `VMware: No 3D enabled`: render por software, esperado en la VM.
  - `WARNING: topic [...] does not appear to be published yet` al empezar `ros2 topic hz`: el puente solo pide datos a Gazebo cuando alguien se suscribe y tarda un momento.
  - `discarding message because the queue is full` en RViz, ocasional: RViz descarta algún scan cuando la TF de ese instante todavía no llega.
  - `gz topic -n 1` a veces imprime dos mensajes; sirve para ver que el ruido es de milímetros.

**Limitaciones**
- **Abanico plano contra cono real.** El VL53L1X ve un cono "relleno" y entrega un valor; el simulado da 9 rayos infinitamente delgados. Un rayo puede colarse por un hueco de 3 cm (entre cajas, en las aberturas de la tarima) que el sensor real probablemente no vería. Se compensa tomando el mínimo.
- **Altura fija (~7.5 cm).** Un obstáculo más bajo pasa por debajo de los rayos. El derrame de líquido no tiene altura ni colisión: solo la cámara podrá detectarlo.
- **Superficies ideales.** Al sensor real le afectan el color y el brillo de la superficie, la luz ambiente y los objetos transparentes; al simulado no: detecta perfecto cualquier objeto con geometría visual. `intensities` siempre vale 0.
- **Frecuencia limitada por la VM**: ~14–15 Hz en tiempo real (20 Hz de simulación), contra hasta 50 Hz del sensor real. Con la cámara y los 3 ToF activos, todo el render es por CPU y RViz baja a ~7 fps.
- **Huecos de cobertura**: 3° sin rayos entre cada lateral y el central (de 13.5° a 16.5° a cada lado).

### Sensor 3: Cámara Logitech C920

#### Hitos

- Link `camera_link` en la posición real del lente de la C920, mirando al frente e inclinado ~6° hacia abajo.
- Sensor `camera` de Gazebo: 640×480, 10 Hz, campo de visión horizontal de 1.22 rad (~70°, como la C920).
- Puentes `/camera/image_raw` (`sensor_msgs/msg/Image`) y `/camera/camera_info` (`sensor_msgs/msg/CameraInfo`) de Gazebo a ROS 2.
- Imagen visible en `rqt_image_view`.
- Nodo `box_detector` corriendo sobre la imagen simulada: detecta las 6 cajas de `prueba.sdf` desde la posición inicial del robot.
- Modelo simplificado (`colmibot_gazebo.urdf` + `gazebo_simple.launch.py`) para correr la simulación con todos los sensores en Parallels (Mac ARM).

#### Cómo llega la imagen de Gazebo a ROS 2

Cadena: sensor camera en el URDF → tópico de Gazebo /camera/image_raw → ros_gz_bridge → sensor_msgs/msg/Image → nodo box_detector → cv_bridge → OpenCV.

#### Modificaciones

- `URDF`: nuevo camera_link + camera_link_joint en xyz="0.056 0 0.138" rpy="0 0.106 0".
- `gz_bridge.yaml`: puentes para /camera/image_raw (Image) y /camera/camera_info (CameraInfo).
colmibotbasics:
- `box_detector.py`: detector de cajas basado en una heurística (no ML). Bysca líneas largas en zonas de color cartón. Solo acepta las líneas con colores distintos en ambos lados. Extiende estas líneas hasta llegar a los extremos de las cajas. Corta la máscara en estas líneas.
- `box_detector_node.py`: nodo que convierte la imagen con `cv_bridge` y llama a `detect_boxes()`.
- `setup.py`: ejecutable box_detector.
- `package.xml`: dependencias cv_bridge, python3-opencv, python3-numpy.

**Mundo `prueba.sdf`**
- Dirección del sol cambiada de `-0.5 0.1 -0.9` a `0.5 0.3 -0.8`: antes iluminaba las cajas desde atrás.
- Cada caja tiene un tono distinto (75–100 % del cartón original; las vecinas difieren ≥ 15 %), todos dentro del rango HSV del detector.

**Modelo simplificado para Parallels**
- `colmibot_gazebo.urdf`: 5 colisiones primitivas (caja, cilindros y esferas, medidas de las mallas STL) en lugar de 54 mallas; sin mallas visuales; mismos joints, DiffDrive y sensores (IMU, cámara, ToF ×3) que el modelo completo, así que los tópicos son iguales.
- `gazebo_simple.launch.py`: argumentos `mundo:=prueba|escenario1` y `control:=true|false`, GUI con `ogre2`, y render por software para Parallels.
- `gazebo_simple.launch.py`: nueva opción `mundo:=escenarioLab` (misma pose inicial que el launch de Tania, sin obstáculos).
- `escenarioLab.sdf`: sol de frente a las cajas (`direction 0.3 0.6 -0.75`) y tonos distintos entre cajas vecinas (factores 0.68–1.10) para que el detector separe las 5 cajas de cada grupo.
- Cámara: `near` de 0.05 a 0.10 m en los dos URDF.

#### Cómo replicarlo

1. Dependencias: `sudo apt update && sudo apt install ros-jazzy-cv-bridge ros-jazzy-rqt-image-view`
2. Compilar y cargar el entorno (en **cada** terminal):
   ```bash
   cd ~/colmibot_ws && colcon build
   source install/setup.bash
   ```
3. Terminal 1, simulación:
   - VMware / VirtualBox: `ros2 launch robot_description gazebo_worP.launch.py`
   - Parallels (Mac ARM): `ros2 launch robot_description gazebo_simple.launch.py`
4. Terminal 2, comprobar la imagen:
   ```bash
   gz topic -l | grep camera
   ros2 topic hz /camera/image_raw
   ros2 run rqt_image_view rqt_image_view     # seleccionar /camera/image_raw
   ```
5. Terminal 3, detector:
   ```bash
   ros2 run colmibotbasics box_detector
   ros2 run colmibotbasics box_detector --ros-args -p tuning:=true   # con sliders HSV
   ```

#### Resultados
- **Antes de los cambios:** 0 cajas. Las 6 caras se veían del mismo color (RGB 79, 70, 61) sin bordes entre ellas, así que la máscara era una sola mancha con más de 6 esquinas y el detector la descartaba.
- **Ahora:** las **6 cajas** detectadas desde la posición inicial del robot.

#### Problemas, soluciones y limitaciones

- **Gazebo se cerraba al iniciar el render de la cámara (Parallels).** El log mostraba `Segmentation fault (Address not mapped to object [0x8])` con un *backtrace* que terminaba en `libEGL_mesa` → `libgallium` → `driCreateNewScreen3`. Pasaba antes de cargar el robot, así que no era el modelo ni falta de RAM (eso se ve como `Killed` / `exit code -9`). Mesa abría por EGL el driver de la GPU virtual de Parallels, y ese driver falla; `LIBGL_ALWAYS_SOFTWARE=1` solo no bastaba.
  **Solución:** `GALLIUM_DRIVER=llvmpipe` y `MESA_LOADER_DRIVER_OVERRIDE=kms_swrast` (incluidas en `gazebo_simple.launch.py`).
- **El detector encontraba 0 cajas:** el sol de `prueba.sdf` iluminaba las cajas desde atrás; las caras que ve la cámara quedaban a contraluz, idénticas y sin bordes. **Solución:** cambiar la dirección del sol, dar un tono distinto a cada caja y separar las cajas por costuras.

**Limitaciones**
- **Falsos positivos por color:** cualquier cosa café o naranja y más o menos rectangular cuenta como caja (la persona geométrica, las tarimas).
- **Cajas idénticas:** si dos cajas pegadas tienen el mismo color y la misma luz, siguen viéndose como una sola; no hay borde que separar.

### Arquitectura de comunicación
| Tópico | Tipo (ROS 2) | Dirección | Sensor |
|---|---|---|---|
| `/imu` | `sensor_msgs/msg/Imu` | Gazebo → ROS 2 | IMU ✅ |
| `/tof/{center,left,right}/scan` | `sensor_msgs/msg/LaserScan` | Gazebo → ROS 2 | ToF ✅ |
| `/camera/image_raw`, `/camera/camera_info` | `sensor_msgs/msg/Image`, `CameraInfo` | Gazebo → ROS 2 | Cámara ✅ |

### Problemas generales
- **`tf2_echo` no imprimía nada dentro de un ciclo `for` con `timeout` y `grep`**: cuando la salida de un programa va a otro (`|`), se acumula en un *buffer* y se pierde si el programa se corta antes de llenarlo.
  **Solución:** correr `tf2_echo` directamente, uno por uno, y cortarlo con `Ctrl+C` (o forzar salida línea por línea con `stdbuf -oL`).

## Escenarios

### Escenario 1

#### Descripción del escenario

Entorno de simulación en Gazebo (`escenario1.sdf`) que representa un almacén completo de $16 \times 10\text{ m}$ con pasillos de $2\text{ m}$ de ancho, diseñado con primitivas geométricas estáticas y motor de render `ogre2` para integrar navegación autónoma, evasión de obstáculos dinámicos e inspección visual con marcadores ArUco.

- **Área de almacenamiento:** 18 grupos de cajas apiladas en dos niveles ($60\text{ cm}$ de altura; 6 cajas por tarima: 3 inferiores `b1..b3` y 3 superiores `t1..t3`) distribuidos en una franja superior (5 grupos), una inferior (6 grupos), una izquierda (3 grupos) y dos islas centrales (2 grupos cada una), montados sobre pallets comerciales sólidos de $1.20 \times 0.80 \times 0.14\text{ m}$.
  - *Acondicionamiento visual:* Las cajas tienen una separación física de $2.0\text{ cm}$ entre sí y alternan tres tonos de cartón contrastados para facilitar la segmentación por bordes/color. Además, en los 3 grupos con marcador ArUco (`grupo_sup_4`, `grupo_isla1_2` y `grupo_inf_4`) la tarima se oscureció para evitar falsos positivos en el detector.
- **Zona de empaquetamiento ($X \in [1, 8]\text{ m},\; Y \in [-2, 2]\text{ m}$):** Dos bandas transportadoras paralelas, un arco de emplayado con rollo de film, una estación etiquetadora, una mesa final de clasificación y una tarima de recepción.
- **Puntos de control con marcadores ArUco (`DICT_4X4_50`, placa de $16 \times 16\text{ cm}$, código de $10 \times 10\text{ cm}$):**
  - `aruco_0` (`model://aruco_marker_0`): ubicado en `grupo_sup_4` (`(0.55, 4.348, 0.225)`), orientado hacia $-Y$.
  - `aruco_1` (`model://aruco_marker_1`): ubicado en `grupo_isla1_2` (`(-4.348, -1.20, 0.225)`), orientado hacia $+X$ sobre el pasillo central.
  - `aruco_2` (`model://aruco_marker_2`): ubicado en `grupo_inf_4` (`(0.80, -4.348, 0.225)`), orientado hacia $+Y$.
- **Obstáculos dinámicos (`obstaculos_escenario1.py`):** Dos cajas rojas que aparecen dinámicamente en los pasillos superior e inferior al aproximarse el robot, obligando a detenerse y conmutar a modo `MANUAL` hasta que el operador las retira y autoriza el regreso a `AUTO`.
- **Robot (Colmibot):** Aparece en la esquina superior derecha ($X = 6.5\text{ m}, Y = 4.5\text{ m}$) con orientación inicial de $-90^\circ$ ($-1.5708\text{ rad}$), apuntando hacia el interior del almacén, con cámara frontal, IMU y 3 sensores ToF activos.

#### Ejecución del escenario

1. **Compilar los paquetes y cargar el entorno:**

   ```bash
   cd ~/colmibot_ws
   colcon build --symlink-install
   source install/setup.bash
   ```

2. **Lanzar el sistema completo integrado** (mundo, obstáculos dinámicos, ruta, freno, ArUco y panel de operador):

   ```bash
   export LIBGL_ALWAYS_SOFTWARE=1
   ros2 launch colmibot_inspect colmibot_escenario1.launch.py
   ```

3. **Variantes de lanzamiento:**

   | Variante | Comando |
   |---|---|
   | Sistema completo por defecto (ruta + obstáculos + 3 ArUco + panel) | `ros2 launch colmibot_inspect colmibot_escenario1.launch.py` |
   | Sin obstáculos dinámicos (recorrido continuo sin pausas manuales) | `ros2 launch colmibot_inspect colmibot_escenario1.launch.py obstaculos:=false` |
   | VM sin GPU (Parallels): robot sin mallas, mismos ArUco y cajas rojas | agregar `robot_simple:=true` |
   | Solo ambiente en Gazebo (sin ruta ni panel de inspección) | `ros2 launch robot_description gazebo_escenario1.launch.py` |

#### Notas

Este escenario sirve como validación integral a escala de almacén de todas las capas del sistema: navegación por odometría + IMU, seguridad ToF, modo dual AUTO/MANUAL, alineación visual con ArUco, conteo de cajas y registro fotográfico de zonas sin marcador.

#### Problemas y soluciones

- **Fallo de renderizado de sensores (ogre):** El plugin de sensores de Gazebo Sim requiere `ogre2` para publicar imágenes y datos LiDAR/ToF. Se configuró `<render_engine>ogre2</render_engine>` dentro de `escenario1.sdf`.

- **Alto consumo de recursos por mallas externas:** Importar modelos detallados como `model://pallet` sobrecarga la GPU integrada. Se sustituyeron los pallets y la maquinaria por primitivas `<box>` y `<cylinder>` estáticas.

- **Mallas del robot no encontradas con `--symlink-install`:** Gazebo no resolvía `package://robot_description/meshes/...` al usar enlaces simbólicos (`Unable to find file with URI`). Se solucionó en `gazebo_escenario1.launch.py`, reemplazando dinámicamente `package://robot_description` por `file://{pkg}` al leer el URDF.

- **Activación prematura de `safety_stop` frente al pallet:** La tarima comercial ($1.20 \times 0.80\text{ m}$) sobresale 25 cm por delante de las cajas donde se pega el ArUco. Con la distancia objetivo original de escenarioLab (0.40 m), el robot quedaba a menos de 15 cm del borde del pallet y disparaba el mensaje `Obstáculo enfrente`. Se configuró `target_distance: 0.90` en `colmibot_escenario1.launch.py`, dejando aproximadamente 65 cm libres frente al pallet durante la alineación.

---

### Ruta escenario 1

#### Funcionamiento

Nodo de navegación e inspección autónoma (`ruta_escenario1.py`) en el paquete `colmibotbasics` que guía al robot por los pasillos del almacén mediante una máquina de estados finitos (`GIRAR` $\rightarrow$ `PAUSA` $\rightarrow$ `AVANZAR` $\rightarrow$ `GIRAR_A_OBJETIVO` $\rightarrow$ `INSPECCION` / `TAREA` $\rightarrow$ `FIN`), publicando en `/cmd_vel_auto` (remapeado en el launch completo).

- **Waypoints y puntos de control (13 tramos):** Lista de tuplas `(wp_x, wp_y, objetivo_xy, ticks_tarea, usar_aruco)` que parte del almacén `(6.5, 4.5)`, recorre el pasillo superior, el pasillo izquierdo, el pasillo central entre islas, el pasillo de empaquetamiento y el pasillo inferior hasta salir en `(7.2, -3.05)`.

  1. **3 puntos de inspección con ArUco + conteo de cajas:**
     - `WP 2` `(0.55, 3.05)` $\rightarrow$ gira hacia `(0.55, 4.35)` (`ArUco 0`, `grupo_sup_4`).
     - `WP 6` `(-3.05, -1.20)` $\rightarrow$ gira hacia `(-4.35, -1.20)` (`ArUco 1`, `grupo_isla1_2`).
     - `WP 12` `(0.80, -3.05)` $\rightarrow$ gira hacia `(0.80, -4.35)` (`ArUco 2`, `grupo_inf_4`).

     En cada uno cede el control a `alinear_aruco` mediante el servicio `/alinear_aruco/iniciar`, que alinea el marcador a `0.90 m`, retrocede a `1.25 m`, captura la imagen en `/inspeccion/foto`, ejecuta `box_detector` y actualiza la tabla en `panel_inspeccion` (`puntos: [0, 1, 2]`).

  2. **1 punto de captura visual sin ArUco:**
     - `WP 9` `(-0.10, 0.00)` $\rightarrow$ gira hacia `(2.00, 0.00)` (apuntando en $+X$ hacia la **Zona de Empaquetamiento**), permanece detenido $3.0\text{ s}$ (`60` ciclos a $20\text{ Hz}$) y guarda una fotografía cruda en `~/colmibot_fotos/zona_empaquetamiento_<timestamp>.png` sin invocar a `box_detector` ni alterar el inventario de estantes.

- **Fusión IMU + Odometría:** El rumbo real (`yaw`) se lee desde `/imu` para evitar deriva en los giros, mientras que `/odom` aporta únicamente el desplazamiento lineal incremental ($\Delta d$), proyectado sobre el ángulo de la IMU para estimar $(X, Y)$ en tiempo real.

- **Integración con seguridad y modo dual:** Al operar bajo `colmibot_escenario1.launch.py`, el robot frena automáticamente ante las dos cajas rojas dinámicas (`safety_stop`), conmuta a `MANUAL` en `mode_manager` y retoma exactamente el waypoint pendiente cuando el operador retira el obstáculo y pulsa **Volver a AUTO**.

#### Diagrama de la máquina de estados y flujo de variables

```text
+-------------------------------------------------------------------+
| ENTRADAS CONTINUAS (Callbacks de sensores y servicios)            |
|  * /imu  ---> yaw (orientación real sin derrape)                  |
|  * /odom ---> paso (Δd) ---> proyectado con yaw ---> (x, y)       |
|  * /alinear_aruco/estado ---> 'LISTO' / 'FALLO'                   |
+---------------------------------+---------------------------------+
                                  |
                                  v
+-------------------------------------------------------------------+
| BUCLE DE CONTROL (20 Hz) -> publica en /cmd_vel_auto              |
|  Lee (objetivo_x, objetivo_y, caja_xy, ticks_tarea, usar_aruco)   |
+---------------------------------+---------------------------------+
                                  |
                                  v
                     +-------------------------+
                     |      estado = GIRAR     |◄--------------------+
                     |  linear.x  = 0.0        |                     |
                     |  angular.z = Kp * error |                     |
                     +------------+------------+                     |
                                  |                                  |
                      |error_angular| <= 0.025 rad                   |
                                  v                                  |
                     +-------------------------+                     |
                     |      estado = PAUSA     |                     |
                     |  contador_pausa: 5 -> 0 |                     |
                     +------------+------------+                     |
                                  |                                  |
                        contador_pausa == 0                          |
                                  v                                  |
                     +-------------------------+                     |
                     |     estado = AVANZAR    |                     |
                     |  linear.x  = 0.14..0.30 |                     |
                     |  angular.z = corrección |                     |
                     +------+-----------+------+                     |
                            |           |                            |
   |error_angular| > 0.21   |           |  distancia <= tol          |
            +---------------+           v                            |
            |              +-------------------------+               |
            +------------->|  ¿caja_xy is not None?  |               |
                           +------+-----------+------+               |
                                  |           |                      |
                             [NO] |           | [SÍ]                 |
            +---------------------+           v                      |
            |                     +-------------------------+       |
            |                     | estado=GIRAR_A_OBJETIVO |       |
            |                     | ang = atan2(dy_obj,dx)  |       |
            |                     +------------+------------+       |
            |                                  |                    |
            |                      |error_obj| <= 0.025 rad         |
            |                                  v                    |
            |                     +-------------------------+       |
            |                     |     ¿usar_aruco?        |       |
            |                     +------+-----------+------+       |
            |                            |           |              |
            |                       [SÍ] |           | [NO]         |
            |                            v           v              |
            |             +-------------------+ +----------------+  |
            |             | estado=INSPECCION | |  estado=TAREA  |  |
            |             | (alinear_aruco)   | | (foto empaque) |  |
            |             +---------+---------+ +-------+--------+  |
            |                       |                   |           |
            |                LISTO / FALLO      contador_tarea == 0 |
            |                       |                   |           |
            +-----------------------+-------------------+           |
                                    v                               |
                       +-------------------------+                  |
                       |   indice_wp += 1        |                  |
                       +------+-----------+------+                  |
                              |           |                         |
             indice_wp < total|           | indice_wp >= total      |
                  +-----------+           v                         |
                  |            +-------------------------+          |
                  |            |       estado = FIN      |          |
                  |            +-------------------------+          |
                  |                                                 |
                  +-----------------(Publica Twist) ----------------+
```

#### Ejecución y réplica

1. **Compilar el espacio de trabajo y cargar el entorno:**

   ```bash
   cd ~/colmibot_ws
   colcon build --symlink-install
   source install/setup.bash
   ```

2. **Lanzar el sistema integrado en una sola terminal:**

   ```bash
   export LIBGL_ALWAYS_SOFTWARE=1
   ros2 launch colmibot_inspect colmibot_escenario1.launch.py
   ```

3. **Operación durante la corrida:**

   - Ante cada caja roja dinámica, el panel cambia a `MANUAL` (`Obstáculo enfrente`). Retirar la caja (o rodearla en manual) y pulsar **Volver a AUTO** para continuar el recorrido.
   - Las fotos de inspección con detecciones (`pc_0_*.png`, `pc_1_*.png`, `pc_2_*.png`) y la captura de la zona de empaquetamiento (`zona_empaquetamiento_*.png`) se almacenan automáticamente en `~/colmibot_fotos/`.

#### Resultados de integración y técnica del conteo

En la corrida completa sobre `escenario1` (Ruta: `FIN wp=14`, Inspección: `LISTO`), el robot completó los 3/3 puntos de control en modo autónomo y registró la siguiente distribución en el panel de operador:

| Punto de control | Ubicación y orientación | Cajas físicas | Cajas detectadas | Eficiencia sobre cajas libres |
|---|---|---:|---:|---:|
| ArUco 0 (`grupo_sup_4`) | Franja superior, cara hacia $-Y$ | 6 | 3 | 60 % (3/5) |
| ArUco 1 (`grupo_isla1_2`) | Pasillo central, cara hacia $+X$ | 6 | 5 | 100 % (5/5) |
| ArUco 2 (`grupo_inf_4`) | Franja inferior, cara hacia $+Y$ | 6 | 1 | 20 % (1/5) |
| **Total** | **3/3 puntos completados** | **18** | **9** | — |

La diferencia entre las 6 cajas físicas por tarima y el conteo reportado por `box_detector` responde a tres factores físicos y algorítmicos comprobados en simulación:

1. **Oclusión parcial por el marcador ArUco (techo efectivo de 5/6 cajas):** La placa blanca de $16 \times 16\text{ cm}$ del ArUco está adherida sobre la cara frontal de la caja inferior central (`b2`). Dado que `box_detector` segmenta por color cartón en el espacio HSV y filtra contornos por solidez, el recuadro blanco fragmenta la máscara de `b2` y hace que sea descartada. Por ello, detectar 5 cajas en ArUco 1 representa el 100 % de las cajas no ocluidas.

2. **Incidencia de la fuente de luz direccional en ogre2:** El mundo utiliza una luz direccional única (`<direction>-0.3 0.3 -0.9</direction>`), mientras que las tres estaciones miran en direcciones ortogonales:
   - **ArUco 1 (+X, iluminación oblicua lateral):** Mantiene el contraste entre tonos de cartón y las ranuras de 2 cm, separando las 5 cajas libres.
   - **ArUco 0 (-Y, iluminación frontal directa):** Satura el canal de brillo (V en HSV) y atenúa la separación visual entre cajas claras contiguas, fusionando regiones que el filtro descarta por relación de aspecto.
   - **ArUco 2 (+Y, contraluz / sombra propia):** Reduce uniformemente la luminancia de toda la cara y funde las cajas oscuras en un solo bloque continuo.

3. **Compromiso entre margen de seguridad y resolución espacial:** Para evitar que el borde sobresaliente del pallet (25 cm) active el paro de seguridad ToF, el robot alinea a 0.90 m y captura a 1.25 m. A esa distancia ($640 \times 480\text{ px}$), la separación física de 2 cm entre cajas equivale apenas a 6–8 px, evidenciando la sensibilidad de la segmentación clásica por color frente a iluminación no uniforme y dejando documentada la migración hacia visión RGB-D o detección basada en aprendizaje profundo (YOLO) como mejora futura.

#### Problemas y soluciones

- **Oscilación angular de `alinear_aruco` a 0.90 m:** Al aumentar la distancia de alineación de 0.40 m a 0.90 m para librar el pallet, la estimación angular de OpenCV sobre un marcador de 10 cm presenta un ruido natural de $\pm 8^\circ$–$10^\circ$, provocando que el nodo agotara los 5 intentos buscando una tolerancia de 1.5 cm y regresara sin tomar foto.
  - **Solución:** Se ajustaron `tol_position: 0.07` (7 cm) y `tol_angle_deg: 6.0` ($6^\circ$) en `colmibot_escenario1.launch.py`, y se añadió el parámetro opcional `foto_en_fallo` (`False` por defecto para no alterar escenarioLab, activado en escenario1) en `alinear_aruco.py` para garantizar la captura de respaldo a 1.25 m.

- **Fusión de cajas contiguas en la máscara HSV:** Con la separación inicial de 2 mm, las cajas se unían en una sola mancha café a 1.25 m de distancia. Se amplió la separación a 2.0 cm y se alternaron tres tonos de cartón en `escenario1.sdf`.

### Escenario Lab

#### Descripción del escenario

Entorno de prueba acotado en Gazebo (`escenarioLab.sdf`) de $6.0 \times 1.0\text{ m}$ totales ($5.0\text{ m}$ de área de almacenamiento y $1.0\text{ m}$ de almacén de robots), diseñado a escala real para validar rutinas de inspección de mercancía y permitir su réplica física en laboratorio.

- **Área de almacenamiento ($5.0 \times 0.50\text{ m}$):** Dos grupos de cajas de $1.0\text{ m}$ de largo apiladas en dos niveles ($60\text{ cm}$ de altura, compuestas por cajas de $30 \times 30 \times 30\text{ cm}$ y $40 \times 30 \times 30\text{ cm}$) colocadas directamente al ras del piso (sin pallets) contra la pared norte ($Y = +0.50\text{ m}$) y separadas $1.50\text{ m}$ entre sí. A la derecha de cada grupo se ubica un poste gris de referencia de $30 \times 20 \times 50\text{ cm}$ sin obstruir la vista frontal.
- **Pasillo de circulación ($6.0 \times 0.50\text{ m}$) y almacén de robots ($1.0 \times 0.50\text{ m}$):** Delimitados lógicamente sin muros perimetrales extra ni marcas de color en el suelo, permitiendo ampliar el ancho del pasillo hacia $-Y$ en futuras iteraciones sin recalcular las coordenadas de las estaciones.
- **Robot (Colmibot):** Aparece exactamente en el centro del área de almacén de robots ($X = 5.50\text{ m}, Y = 0.25\text{ m}$) con orientación inicial de $-90^\circ$ ($-1.5708\text{ rad}$) mirando hacia la salida al pasillo.

#### Ejecución del escenario

1. **Compilar el paquete con enlaces simbólicos y cargar el entorno:**

   ```bash
   cd ~/colmibot_ws
   colcon build --packages-select robot_description --symlink-install
   source install/setup.bash
   ```

2. **Lanzar la simulación completa (mundo, robot, sensores y puente ROS 2):**

   ```bash
   ros2 launch robot_description gazebo_escenarioLab.launch.py
   ```

3. **(Opcional) Inspeccionar únicamente el mundo en Gazebo sin lanzar el robot:**

   ```bash
   gz sim ~/colmibot_ws/src/robot_description/worlds/escenarioLab.sdf
   ```

#### Notas

A diferencia del Escenario 1, este entorno fue dimensionado ($6 \times 1\text{ m}$) para ser replicable físicamente en laboratorio y sirve como banco de pruebas para algoritmos de visión e inspección antes de integrarlos en el almacén completo.

#### Problemas y soluciones

- **Restricción de espacio en pasillo estrecho ($50\text{ cm}$):** Dado el ancho del Colmibot ($\sim 24\text{ cm}$), el margen lateral disponible es de aproximadamente $13\text{ cm}$ por lado. Se eliminaron paredes laterales y zonas pintadas en el suelo para evitar obstrucciones visuales y facilitar una eventual ampliación del pasillo hacia $-Y$.
- **Postes de referencia sin oclusión:** Los postes grises de $30 \times 20 \times 50\text{ cm}$ se ubicaron lateralmente al final de cada grupo de cajas ($X = 1.15\text{ m}$ y $X = 3.65\text{ m}$, $Y = 0.12\text{ m}$) dentro de la franja de almacenamiento para no invadir el pasillo ni tapar las cajas durante la captura de imágenes.

## Rutas

### Ruta escenario 1

#### Funcionamiento

Nodo de navegación autónoma (`ruta_escenario1.py`) en el paquete `colmibotbasics` que guía al robot a través de los pasillos del almacén mediante una máquina de estados finitos (GIRAR $\rightarrow$ PAUSA $\rightarrow$ AVANZAR) publicando comandos de velocidad en `/cmd_vel`.

- **Waypoints:** Lista de 9 coordenadas $(X, Y)$ en metros alineadas con el centro de cada pasillo, partiendo desde el almacén (6.5, 4.5), recorriendo el pasillo superior, el pasillo izquierdo, los dos pasillos entre islas, un retorno breve en el pasillo inferior y la salida en (7.2, -3.05). En cada punto el robot gira sobre su propio eje antes de avanzar para mantener la cámara frontal apuntando siempre hacia el frente.
- **Fusión IMU + Odometría:** El rumbo real (yaw) se lee directamente desde `/imu` para evitar el error por patinaje de ruedas, mientras que `/odom` aporta únicamente el desplazamiento lineal incremental ($\Delta d$), el cual se proyecta sobre el ángulo de la IMU para calcular la posición global $(X, Y)$ en tiempo real.
- **Preparación para sensores:** Incluye suscripciones activas a `/tof/center/scan` y `/camera/image_raw` con una bandera de pausa (`obstaculo_detectado`) lista para integrar detección de personas u obstáculos.

#### Diagrama de la máquina de estados y flujo de variables

```plaintext
+-------------------------------------------------------------------+
| ENTRADAS CONTINUAS (Callbacks de sensores a /odom e /imu)         |
|  * /imu  ---> yaw (orientación real sin derrape)                  |
|  * /odom ---> paso (Δd) ---> proyectado con yaw ---> (x, y)       |
|  * /tof  ---> distancia_min_tof ---> obstaculo_detectado          |
+---------------------------------+---------------------------------+
                                  |
                                  v
+-------------------------------------------------------------------+
| BUCLE DE CONTROL (20 Hz)                                          |
|  1. Verifica: ¿obstaculo_detectado == True?                       |
|     └─► [SÍ]: Publica cmd = Twist(0, 0) y detiene el ciclo.       |
|     └─► [NO]: Toma objetivo = waypoints[indice_wp] y calcula:     |
|               * distancia = hypot(objetivo_x - x, objetivo_y - y) |
|               * error_angular = angulo_deseado - yaw              |
+---------------------------------+---------------------------------+
                                  |
                                  v
                     +-------------------------+
                     |      estado = GIRAR     |◄--------------------+
                     |  linear.x  = 0.0        |                     |
                     |  angular.z = Kp * error |                     |
                     +------------+------------+                     |
                                  |                                  |
                      |error_angular| <= 0.025 rad                   |
                                  v                                  |
                     +-------------------------+                     |
                     |      estado = PAUSA     |                     |
                     |  linear.x  = 0.0        |                     |
                     |  angular.z = 0.0        |                     |
                     |  contador_pausa: 5 -> 0 |                     |
                     +------------+------------+                     |
                                  |                                  |
                        contador_pausa == 0                          |
                                  v                                  |
                     +-------------------------+                     |
                     |     estado = AVANZAR    |                     |
                     |  linear.x  = 0.14..0.30 |                     |
                     |  angular.z = corrección |                     |
                     +------+-----------+------+                     |
                            |           |                            |
   |error_angular| > 0.21   |           |  distancia <= 0.07 m       |
   (desvío en tramo largo)  |           |  (llegó al waypoint)       |
            +---------------+           v                            |
            |              +-------------------------+               |
            +------------->|   indice_wp += 1        |               |
                           +------+-----------+------+               |
                                  |           |                      |
       indice_wp < len(waypoints) |           | indice_wp >= total   |
       (quedan puntos)            |           | (ruta terminada)     |
            +---------------------+           v                      |
            |                     +-------------------------+       |
            +-------------------->|       estado = FIN      |       |
                                  |  linear.x  = 0.0        |       |
                                  |  angular.z = 0.0        |       |
                                  +-------------------------+       |
                                                                     |
                                   (Publica Twist en /cmd_vel) ------+
```

#### Ejecución y réplica

1. **Registrar el ejecutable** en `src/colmibotbasics/setup.py` dentro de `console_scripts`:

   ```python
   'ruta_escenario1 = colmibotbasics.ruta_escenario1:main',
   ```

2. **Compilar el espacio de trabajo y cargar el entorno:**

   ```bash
   cd ~/colmibot_ws
   colcon build --packages-select robot_description colmibotbasics
   source install/setup.bash
   ```

3. **Lanzar el escenario en la Terminal 1:**

   ```bash
   ros2 launch robot_description gazebo_escenario1.launch.py
   ```

4. **Ejecutar la ruta en la Terminal 2:**

   ```bash
   source ~/colmibot_ws/install/setup.bash
   ros2 run colmibotbasics ruta_escenario1
   ```

#### Notas

Este escenario puede servir como referencia para la simulación de un almacén, aunque no puede ser replicado físicamente.

#### Problemas y soluciones

- **Desviación progresiva de la trayectoria:** El deslizamiento de las ruedas en los giros introducía error en el ángulo de `/odom`, desviando al robot hacia la zona de empaquetamiento. Se resolvió sustituyendo el yaw de odometría por la lectura directa de `/imu` y reduciendo la velocidad angular máxima a 0.55 rad/s con una pausa de estabilización de 0.25 s tras cada giro.
- **Bloqueo de GUI y fallos de carga con `--symlink-install`:** Los enlaces simbólicos y procesos residuales de Gazebo provocaban conflictos de rutas en las mallas y bloqueos al abrir la interfaz. Se solucionó limpiando procesos previos (`pkill -9 -f "gz sim"`), eliminando `build/` e `install/` y compilando sin `--symlink-install`.

### Ruta escenario Lab

#### Funcionamiento

Nodo de navegación e inspección autónoma (`ruta_escenarioLab.py`) en el paquete `colmibotbasics` que amplía la máquina de estados finitos (GIRAR $\rightarrow$ PAUSA $\rightarrow$ AVANZAR $\rightarrow$ GIRAR_A_OBJETIVO $\rightarrow$ TAREA $\rightarrow$ FIN) para detenerse frente a estaciones de almacenamiento, apuntar la cámara frontal hacia los grupos de cajas, ejecutar una tarea temporizada y regresar a su posición inicial.

- **Waypoints con objetivos de inspección:** Lista de 6 tuplas con formato `(wp_x, wp_y, objetivo_xy, ticks_tarea)`:
  1. Sale del almacén hacia el centro del pasillo (5.50, -0.25).
  2. Avanza al centro del Grupo 2 de cajas (3.00, -0.25), rota hacia (3.00, 0.35) y permanece detenido 3.0 s (60 ciclos a 20 Hz).
  3. Avanza al centro del Grupo 1 de cajas (0.50, -0.25), rota hacia (0.50, 0.35) y permanece detenido 3.0 s.
  4. Llega al extremo del pasillo (0.25, -0.25) dejando margen de giro seguro.
  5. Regresa en línea recta hasta la entrada del almacén (5.50, -0.25) sin detenerse en las cajas.
  6. Entra al almacén (5.50, 0.25) y gira apuntando hacia (5.50, -1.00) para quedar en la misma pose inicial ($-90^\circ$).
- **Cálculo dinámico de orientación (`atan2`):** En el estado `GIRAR_A_OBJETIVO`, el robot calcula automáticamente el ángulo hacia la coordenada $(obj_x, obj_y)$ del objeto mediante $\text{atan2}(\text{obj}_y - y,\; \text{obj}_x - x)$, permitiendo reutilizar el mismo controlador en escenarios con estantes en distintas orientaciones.
- **Ajuste de precisión para pasillo estrecho:** Se redujo la tolerancia de llegada a 0.035 m ($3.5\text{ cm}$) y la velocidad lineal al rango 0.10..0.25 m/s para centrar al robot frente a cada grupo de cajas antes de rotar.

#### Diagrama de la máquina de estados y flujo de variables

```plaintext
+-------------------------------------------------------------------+
| ENTRADAS CONTINUAS (Callbacks de sensores a /odom e /imu)         |
|  * /imu  ---> yaw (calibrado con imu_yaw_inicial + delta_yaw)     |
|  * /odom ---> paso (Δd) ---> proyectado con yaw ---> (x, y)       |
|  * /tof  ---> distancia_min_tof ---> obstaculo_detectado          |
+---------------------------------+---------------------------------+
                                  |
                                  v
+-------------------------------------------------------------------+
| BUCLE DE CONTROL (20 Hz)                                          |
|  1. Verifica: ¿obstaculo_detectado == True?                       |
|     └─► [SÍ]: Publica cmd = Twist(0, 0) y detiene el ciclo.       |
|     └─► [NO]: Lee (objetivo_x, objetivo_y, caja_xy, ticks_tarea)  |
+---------------------------------+---------------------------------+
                                  |
                                  v
                     +-------------------------+
                     |      estado = GIRAR     |◄--------------------+
                     |  linear.x  = 0.0        |                     |
                     |  angular.z = Kp * error |                     |
                     +------------+------------+                     |
                                  |                                  |
                      |error_angular| <= 0.025 rad                   |
                                  v                                  |
                     +-------------------------+                     |
                     |      estado = PAUSA     |                     |
                     |  contador_pausa: 5 -> 0 |                     |
                     +------------+------------+                     |
                                  |                                  |
                        contador_pausa == 0                          |
                                  v                                  |
                     +-------------------------+                     |
                     |     estado = AVANZAR    |                     |
                     |  linear.x  = 0.10..0.25 |                     |
                     |  angular.z = corrección |                     |
                     +------+-----------+------+                     |
                            |           |                            |
   |error_angular| > 0.21   |           |  distancia <= 0.035 m      |
            +---------------+           v                            |
            |              +-------------------------+               |
            +------------->|  ¿caja_xy is not None?  |               |
                           +------+-----------+------+               |
                                  |           |                      |
                             [NO] |           | [SÍ]                 |
            +---------------------+           v                      |
            |                     +-------------------------+       |
            |                     | estado=GIRAR_A_OBJETIVO |       |
            |                     | ang = atan2(dy_obj,dx)  |       |
            |                     +------------+------------+       |
            |                                  |                    |
            |                      |error_obj| <= 0.025 rad         |
            |                                  v                    |
            |                     +-------------------------+       |
            |                     |      estado = TAREA     |       |
            |                     |  contador_tarea: N -> 0 |       |
            |                     +------------+------------+       |
            |                                  |                    |
            |                        contador_tarea == 0            |
            |                                  |                    |
            +-----------------+----------------+                    |
                              v                                      |
                 +-------------------------+                         |
                 |   indice_wp += 1        |                         |
                 +------+-----------+------+                         |
                        |           |                                |
       indice_wp < total|           | indice_wp >= total             |
            +-----------+           v                                |
            |            +-------------------------+                 |
            |            |       estado = FIN      |                 |
            |            |  linear.x  = 0.0        |                 |
            |            |  angular.z = 0.0        |                 |
            |            +-------------------------+                 |
            |                                                        |
            +----------------------(Publica Twist en /cmd_vel) ------+
```

#### Ejecución y réplica

1. **Registrar el ejecutable** en `src/colmibotbasics/setup.py` dentro de `console_scripts`:

   ```python
   'ruta_escenarioLab = colmibotbasics.ruta_escenarioLab:main',
   ```

2. **Compilar el espacio de trabajo y cargar el entorno:**

   ```bash
   cd ~/colmibot_ws
   colcon build --packages-select robot_description colmibotbasics
   source install/setup.bash
   ```

3. **Lanzar el escenario en la Terminal 1:**

   ```bash
   ros2 launch robot_description gazebo_escenarioLab.launch.py
   ```

4. **Ejecutar la ruta en la Terminal 2:**

   ```bash
   source ~/colmibot_ws/install/setup.bash
   ros2 run colmibotbasics ruta_escenarioLab
   ```

#### Notas

La arquitectura de estados implementada en este nodo (`GIRAR_A_OBJETIVO` + `TAREA`) es directamente extrapolable al Escenario 1 en futuras iteraciones sin modificar el controlador, requiriendo únicamente actualizar los waypoints de los pasillos y las coordenadas $(X, Y)$ de cada grupo de cajas a inspeccionar.

#### Problemas y soluciones

- **Reutilización de orientación en escenarios complejos:** Hardcodear ángulos fijos de inspección obligaría a recalcular manualmente hacia dónde voltear en cada pasillo; al pasar las coordenadas globales `(obj_x, obj_y)` del objeto y calcular el ángulo con `math.atan2`, el robot apunta su cámara con precisión desde cualquier dirección de llegada.
- **Centrado frente a las cajas en pasillo de $50\text{ cm}$:** Con la tolerancia de llegada de 0.07 m usada en pasillos anchos, el robot podía detenerse ligeramente desfasado del eje central de las cajas; se ajustó el umbral a 0.035 m y la velocidad lineal mínima a 0.10 m/s para garantizar un encuadre centrado antes de iniciar el estado `TAREA`.

## Obstáculos

Para validar el comportamiento reactivo del Colmibot ante interrupciones en el corredor sin comprometer el rendimiento de Gazebo (*Real Time Factor* estable en ~40–45%), los obstáculos se diseñaron en archivos SDF independientes fuera de `escenarioLab.sdf`, utilizando primitivas geométricas ligeras con colisión física y sombras dinámicas desactivadas (`<cast_shadows>false</cast_shadows>`).

### Modelos implementados

* **Persona en movimiento (`persona_geometrica.sdf`):** Cilindro vertical (`0.10 m` de radio × `1.50 m` de altura) controlado mediante el plugin `VelocityControl`. Aparece frente al primer poste (`X = 3.65 m, Y = -0.50 m`), cruza perpendicularmente sobre el eje $Y$ a `0.15 m/s` hasta detenerse en el centro del pasillo (`Y = -0.25 m`), permanece unos segundos bloqueando la ruta para verificar el frenado automático mediante los sensores ToF, regresa a su punto de origen y se elimina de la simulación mediante el nodo `remove` de `ros_gz_sim`.
* **Obstáculo fijo de regreso (`obstaculo_regreso.sdf`):** Caja estática (`0.35 × 0.35 × 0.40 m`, `<static>true</static>`) con colisión física que aparece en el centro del pasillo (`X = 2.40 m, Y = -0.25 m`) 5 segundos después de que la persona desaparece. Su función es bloquear de forma permanente el corredor para validar la detención segura y la transición a teleoperación manual. *(Paso 6: se movió de `X = 2.50` a `2.40` para dejar ≥ 0.40 m libres frente al punto de control 2; ver la limitación "Objetos cerca de un punto de control" en la sección de paro por obstáculo.)*
* **Persona fija (`persona_fija.sdf`, paso 6):** el mismo cilindro que la persona en movimiento, pero estático y sin control de velocidad, en `(4.50, -0.25)`, sobre la primera recta de la ruta. Aparece a los 5 s y se queda hasta que el operador la quita (`ros2 run ros_gz_sim remove --ros-args -p world_name:=escenarioLab -p entity_name:=persona_fija`). Es la opción por defecto porque no depende del reloj real: con la simulación a ~0.4×, la persona que cruza se iba antes de que llegara el robot. La persona en movimiento sigue disponible con `persona_fija:=false`.

### Secuencia temporal y calibración

La aparición, movimiento y eliminación de los modelos se gestiona mediante bloques `TimerAction` en `gazebo_escenarioLab.launch.py`, contabilizados en segundos de reloj real desde el lanzamiento (incluyendo un margen inicial de `15 s` para la carga de la interfaz gráfica):

| Tiempo real (`period`) | Evento en simulación |
| :--- | :--- |
| `15.0 s` | Inserción de `persona_geometrica` en `(3.65, -0.50)` avanzando hacia `+Y`. |
| `19.5 s` | Detención de la persona en el centro del pasillo (`Y ≈ -0.25`). |
| `25.0 s` | Retorno de la persona hacia `-Y` (`-0.15 m/s`). |
| `29.5 s` – `30.0 s` | Detención en el punto de origen y eliminación completa del modelo en Gazebo. |
| `35.0 s` | Inserción de `obstaculo_regreso` en `(2.40, -0.25)` de forma permanente. |

> **Nota de calibración para corrida completa:** Los tiempos anteriores corresponden a una secuencia rápida de validación. Dado que la simulación corre a un RTF aproximado de `40–45%` y el robot completa la ida e inicia el regreso alrededor de los `46.7 s` de *Sim Time* (`~111 s` en tiempo real desde que arranca el nodo de navegación), para evaluar la ruta completa deberá incrementarse el parámetro `period` de `crear_obstaculo` a `~115–120 s` para que la caja aparezca exclusivamente durante el trayecto de vuelta.

### Ejecución con y sin obstáculos

El archivo `gazebo_escenarioLab.launch.py` incluye el argumento booleano `obstaculos` (`true` por defecto) para alternar entre pruebas limpias de navegación/inspección y pruebas con obstrucciones, y desde el paso 6 el argumento `persona_fija` (`true` por defecto; `false` = persona que cruza con timers).

> **Desde el paso 6**, este launch es solo el **ambiente** (ya no arranca el control PS). Para el sistema completo (control PS, freno, modos y ruta) se usa `ros2 launch colmibot_inspect colmibot_escenarioLab.launch.py [ruta:=true] [obstaculos:=false] [persona_fija:=false]`; ver la sección de paro por obstáculo.

* **Lanzamiento con obstáculos activos (por defecto):**
  ```bash
  ros2 launch robot_description gazebo_escenarioLab.launch.py
  ```

* **Lanzamiento sin obstáculos (corredor despejado):**
  ```bash
  ros2 launch robot_description gazebo_escenarioLab.launch.py obstaculos:=false
  ```

## Paro por obstáculo, foto y decisión (H2 y H3)

> Rama: `paro-foto-decision` · Paquete nuevo: `colmibot_inspect` · Estado: **pasos 0–6 ✅ en `main` (PR #17)**; 7–8 en curso

### Descripción breve

Objetivo de la fase: que el robot, mientras recorre una ruta automática,

1. **se detenga solo** si tiene un obstáculo enfrente (H3);
2. **tome una foto** de lo que lo detuvo y la clasifique (cámara + `box_detector` + ArUco, sin IA);
3. **decida**: si es un punto de control (caja con ArUco), lo registra; si es otra cosa, manda una alerta y pasa a **modo manual** (H2).

Hoy (paso 6) el sistema completo ya recorre `escenarioLab` en automático, frena ante la persona y la caja, pasa a MANUAL, deja al operador quitar o rodear el obstáculo y reanuda la ruta en el waypoint pendiente. Se lanza con un solo comando:

```bash
ros2 launch colmibot_inspect colmibot_escenarioLab.launch.py ruta:=true
```

#### Arquitectura por capas

![Arquitectura por capas](docs/img/arquitectura_modo_dual.png)

El sistema se organiza en cuatro capas. Las líneas punteadas son lo pendiente (ArUco e inspector, pasos 7–8) o el aviso `/safety/obstacle`.

| Capa | Qué contiene | Responsabilidad |
|---|---|---|
| 1. Ambiente | Gazebo (`escenarioLab`), robot, `ros_gz_bridge`, obstáculos | El mundo y los sensores simulados |
| 2. Orquestadores | `ruta_escenarioLab`, `mode_manager`, `inspector` (paso 8) | Deciden **qué** hace el robot y **quién** manda |
| 3. Seguridad | `safety_stop` | Último filtro antes de las ruedas: **único** publicador de `/cmd_vel` |
| 4. Componentes | `tof_to_range`, control PS / teclado, `aruco_opencv` (paso 7) | Traducen sensores y personas a mensajes de ROS |

Grafo real del sistema corriendo (`rqt_graph`), que coincide con el diagrama:

![Grafo de nodos y tópicos](docs/img/rosgraph.svg)

### 1. Ambiente

- **Mundo:** `escenarioLab.sdf` (pasillo de 6 × 0.5 m, robot en (5.50, 0.25) mirando a −y, grupos de cajas 1 y 2 contra la pared y = 0.50, postes grises y marcadores ArUco ID 0 e ID 1 en los puntos de inspección).
- **`gazebo_escenarioLab.launch.py` ahora es solo el ambiente:** Gazebo, `robot_state_publisher`, aparición del robot, `ros_gz_bridge` y obstáculos. **Ya no arranca el control PS** (`joy_node` + `play_station_turtle_controller`): ahora va en el launch completo, hacia `/cmd_vel_teleop`, para que pase por el interruptor de modos y por el freno.
- **Obstáculos para la prueba** (ver también la sección [Obstáculos](#obstáculos)):
  - `persona_fija` (nuevo, por defecto): persona quieta en (4.50, −0.25), sobre la primera recta de la ruta. El operador la quita con `ros_gz_sim remove`. No depende del reloj real.
  - `obstaculo_regreso`: caja roja en **(2.40, −0.25)** (antes 2.50; ver *Limitaciones* más abajo).
  - La persona que cruza con timers queda disponible con `persona_fija:=false`.

### 2. Orquestadores

#### `ruta_escenarioLab` (Tania), sin cambios en su código

El launch completo la remapea: `/cmd_vel` → `/cmd_vel_auto`. Así la ruta ya no habla con las ruedas, sino con `mode_manager`. No hizo falta modificarla para "pausarla": es un control de **lazo cerrado sobre la pose**, así que si `mode_manager` no deja pasar sus órdenes, el robot no avanza, la distancia al waypoint no cambia y `indice_wp` no avanza. Mientras tanto, su `odom_callback` sigue integrando la posición (también durante MANUAL), y al reanudar, si el rumbo quedó desviado más de 12°, la ruta vuelve a `GIRAR` y se realinea sola.

#### `mode_manager`: interruptor AUTO / MANUAL (H2)

Interruptor de dos posiciones entre las dos fuentes de velocidad:

| Modo | Pasa a `/cmd_vel_mux` | Recorte | Bloqueado |
|---|---|---|---|
| **AUTO** (al arrancar) | `/cmd_vel_auto` (la ruta) | 0.3 m/s y 0.6 rad/s | Control PS / teclado |
| **MANUAL** | `/cmd_vel_teleop` (control PS / teclado) | 0.2 m/s y 0.5 rad/s | La ruta (queda congelada) |

- Publica a 20 Hz (reloj simulado). Si la fuente elegida lleva más de 0.3 s callada, manda cero.
- **Estado:** `/mode` (`std_msgs/String`: `AUTO`/`MANUAL`) y `/estop_active` (`std_msgs/Bool`), con QoS *transient_local* (quien se conecta tarde recibe el último valor).
- **Servicios** (un botón por dirección; presionarlo de más no hace daño, solo responde "ya estaba"):

| Servicio | Tipo | Qué hace |
|---|---|---|
| `/colmibot/request_manual` | `std_srvs/Trigger` | AUTO → MANUAL. Lo usará el `inspector` (paso 8) |
| `/colmibot/resume_auto` | `std_srvs/Trigger` | MANUAL → AUTO **solo con doble llave**: el operador lo pide y además los 3 ToF están frescos y libres (central > 0.33 m, laterales > 0.25 m). Si no, responde `success=False` y qué sensor lo impide |
| `/colmibot/estop` | `std_srvs/SetBool` | `true`: cero velocidad en cualquier modo y pasa a MANUAL. `false`: libera, pero **sigue en MANUAL** (volver a AUTO siempre es decisión humana) |

- **Regla temporal hasta el `inspector` (`manual_on_obstacle`):** pasa a MANUAL si hay obstáculo **y la ruta está pidiendo avanzar** (`/cmd_vel_auto` con `linear.x > 0`) durante más de 0.5 s. Girar en el lugar o estar quieto en una TAREA junto a algo cercano **no** manda a MANUAL. La regla solo se activa después de recibir lecturas de los 3 ToF (al arrancar, "sin datos" frena pero no manda a MANUAL).
- **Nunca vuelve a AUTO solo:** aunque los sensores queden libres, hace falta `resume_auto`.
- **Registro:** cada evento en `~/colmibot_logs/modos.csv` (`hora_real, t_sim, evento, modo_antes, modo_despues, motivo, x_odom, y_odom, tiempo_manual_s`). `tiempo_manual_s` es el tiempo del operador, en segundos simulados (dato para evaluar H2). `x_odom, y_odom` salen de `/odom`, que empieza en (0, 0) donde aparece el robot.

Se descartó `twist_mux`: en él el operador siempre tiene prioridad y no permite bloquear el control en AUTO y la ruta en MANUAL a la vez.

#### Modo dual: flujo acordado

1. **AUTO** (por defecto): la ruta manda y el control está bloqueado. El **paro de emergencia** funciona siempre.
2. **Encuentra algo**: `safety_stop` frena. Si la ruta quiere avanzar y no puede → MANUAL (hoy por la regla temporal; en el paso 8, el `inspector` tomará la foto y decidirá).
3. **MANUAL**: el operador quita el obstáculo o lo rodea con el control. La ruta se congela pero sigue calculando la posición; el freno sigue activo.
4. **Volver a AUTO**: `resume_auto` con doble llave (operador + sensores).
5. Al reanudar, la ruta va al waypoint pendiente; si se topa con algo, vuelve al punto 2.

#### Inspección en los puntos de control (Elena)

Cuando la ruta llega a un punto de control, en lugar de quedarse 3 s quieta le cede el control a `alinear_aruco`:

1. `ruta_escenarioLab` llega al waypoint, gira hacia las cajas y llama `/alinear_aruco/iniciar` (`std_srvs/Trigger`). Mientras tanto **deja de publicar** en `/cmd_vel_auto` para no pelear con `alinear_aruco`.
2. `alinear_aruco` mide el marcador con `aruco_opencv` y se acomoda de frente a él, a 0.40 m. Para eso hace ciclos de medir (robot quieto) → moverse con odometría → volver a medir.
3. Retrocede en línea recta hasta quedar a **1.25 m** de las cajas, donde la cámara ve el grupo completo (1 m de ancho × 0.60 m de alto).
4. Espera 1 s quieto, toma la foto, la guarda en `~/colmibot_fotos/pc_<ID>_<fecha>.png` (y `_cajas.png` con las cajas marcadas) y la publica en `/inspeccion/foto`. `box_detector` la procesa.
5. Regresa al punto donde empezó la inspección y publica `LISTO` en `/alinear_aruco/estado`. La ruta continúa al siguiente waypoint.

`alinear_aruco` publica en `/cmd_vel_auto`, así que pasa por `mode_manager` (AUTO, máx. 0.3 m/s) y `safety_stop` como la ruta. Se acerca a 0.40 m del marcador para que el ToF central quede a ~0.36 m de las cajas, arriba del umbral de frenado (0.28 m).

**Si algo falla:**

| Caso | Qué hace |
|---|---|
| `alinear_aruco` no está corriendo o no ve ningún marcador | La ruta espera los 3 s de siempre (`TAREA`) y sigue |
| Pierde el marcador o no se alinea en 5 intentos | Regresa al punto donde empezó y publica `FALLO`; la ruta sigue |
| La inspección tarda más de 300 s (reloj real), p. ej. porque pasó a MANUAL | La ruta sigue sola |

**Cambios en `ruta_escenarioLab` (Tania):** parámetro `inspeccion_aruco`, **apagado por defecto** (sin él, la ruta hace lo mismo que antes). Además publica `/ruta/estado` (`std_msgs/String`, transient_local) con el estado y el waypoint, p. ej. `"INSPECCION wp=2"`.


### 3. Seguridad

#### `safety_stop`

Se coloca entre `/cmd_vel_mux` y `/cmd_vel` y es el **único** publicador de `/cmd_vel`.

- **Umbral por sensor** (frena / libera):

| Sensor | Frena | Libera | Por qué |
|---|---|---|---|
| Central | < 0.28 m | > 0.33 m | Experimento del paso 5: a ≤ 0.3 m/s queda a ≥ ~24.5 cm |
| Laterales | < 0.20 m | > 0.25 m | Apuntan a ±30°; en un pasillo angosto ven los postes de lado. Con 0.28 m frenaba en falso junto al poste gris (ToF derecho = 0.272 m) |

- **Histéresis:** frena a un umbral y libera a otro mayor, para no "tartamudear".
- **Solo anula el avance** (`linear.x > 0`): girar y retroceder siguen permitidos, también en MANUAL.
- **Watchdogs:** ToF callado más de 0.3 s → bloquea (falla segura); sin órdenes más de 0.5 s → manda cero (el DiffDrive de Gazebo no tiene timeout).
- Publica siempre `/cmd_vel` y `/safety/obstacle` (`std_msgs/Bool`).
- El experimento de frenado está en *Resultados*, más abajo.

### 4. Componentes

#### 4.1 Funcionamiento de componentes

| Nodo | Paquete | Capa | Entra | Sale | Qué hace | Parámetros clave |
|---|---|---|---|---|---|---|
| `tof_to_range` | `colmibot_inspect` | Componentes | `/tof/{center,left,right}/scan` | `/tof/{center,left,right}/range` | Un `Range` por ToF con el mínimo de los 9 rayos válidos (REP 117: `-inf` demasiado cerca, `+inf` nada) | `sensors` |
| `joy_node` + `colmibot_controller` | `joy`, `colmibotbasics` | Componentes | Control PS (`/joy`) | `/cmd_vel_teleop` (remapeo) | Control manual: publica solo mientras se mantiene X; al soltarlo manda un cero (máx. 0.15 m/s, 0.8 rad/s) | remapeo en el launch |
| `teleop_twist_keyboard` | externo | Componentes | Teclado | `/cmd_vel_teleop` | Control manual sin joystick (terminal aparte) | `speed:=0.1`, `turn:=0.5` |
| `aruco_opencv` | externo | Componentes | `/camera/image_raw` | `/aruco_detections` | Detecta los ArUco (configurado por Elena en `aruco_tracker.yaml`) | `marker_dict 4X4_50`, `marker_size 0.10` |
| `ruta_escenarioLab` | `colmibotbasics` | Orquestadores | `/imu`, `/odom`, `/alinear_aruco/estado` | `/cmd_vel_auto` (remapeo), `/ruta/estado` | Waypoints con puntos de control (GIRAR → AVANZAR → GIRAR_A_OBJETIVO → INSPECCION o TAREA) | `ruta:=true`, `inspeccion_aruco` |
| `alinear_aruco` | `colmibotbasics` | Orquestadores | `/aruco_detections`, `/odom`, `/camera/image_raw` | `/cmd_vel_auto`, `/inspeccion/foto`, `/inspeccion/resultado` (JSON: `marker_id`, `cajas`, `foto`), `~/estado`, fotos en disco | Inspección del punto de control: alinear → retroceder → foto → regresar | `target_distance 0.40`, `distancia_foto 1.25`, `auto_start false` |
| `box_detector` | `colmibotbasics` | Componentes | `/inspeccion/foto` | ventanas, log | Cuenta cajas en cada foto de inspección | `image_topic`, `log_all` |
| `panel_inspeccion` | `colmibotbasics` | Operador | `/mode`, `/estop_active`, `/ruta/estado`, `/safety/obstacle`, `/alinear_aruco/estado`, `/inspeccion/resultado` | servicios de `mode_manager` | Panel Tkinter: modo, botones AUTO/MANUAL/paro, cajas por punto de control y obstrucciones en la ruta | `puntos [1, 0]`, `obstruccion_union 2.0` |
| `mode_manager` | `colmibot_inspect` | Orquestadores | `/cmd_vel_auto`, `/cmd_vel_teleop`, ToF, `/safety/obstacle`, `/odom` | `/cmd_vel_mux`, `/mode`, `/estop_active`, servicios, CSV | Interruptor AUTO/MANUAL, doble llave, paro de emergencia | `auto_max_linear 0.3`, `manual_max_linear 0.2`, `obstacle_hold 0.5`, `manual_on_obstacle` |
| `safety_stop` | `colmibot_inspect` | Seguridad | `/cmd_vel_mux`, ToF | `/cmd_vel`, `/safety/obstacle` | Freno por obstáculo, único publicador de `/cmd_vel` | `stop_distance 0.28`, `lateral_stop_distance 0.20` |
| `brake_test` | `colmibot_inspect` | Herramienta | ToF central, `/safety/obstacle`, `/odom` | `/cmd_vel_mux`, CSV | Experimento de frenado (paso 5). **Se corre sin `mode_manager`** (los dos publican en `/cmd_vel_mux`) | `speeds` |
| `inspector` | `colmibot_inspect` | Orquestadores | `/safety/obstacle`, imagen, ArUco, `/odom` | foto, alerta, `request_manual` | Pendiente (paso 8) | — |

### Conceptos

- **`sensor_msgs/Range`**: mensaje estándar para un sensor que mide **una** distancia (sonar, IR, ToF). Es lo que mandará el ESP32 por cada VL53L1X real.
- **REP 117**: convención de ROS para `Range`. `+inf` = nada detectado dentro del alcance (libre); `-inf` = algo más cerca que `min_range` (demasiado cerca); un número entre `min_range` y `max_range` = distancia medida.
- **Histéresis**: frenar a un umbral (0.28 m) y liberar a otro mayor (0.33 m), para que el ruido del sensor no haga "tartamudear" al robot alrededor del umbral. Como un termostato.
- **Watchdog**: si un sensor deja de publicar, se trata como obstáculo (no saber qué hay enfrente es tan peligroso como ver algo). Si nadie manda órdenes de velocidad, se manda cero, porque el DiffDrive de Gazebo no tiene timeout y seguiría con la última orden.
- **Tiempo simulado (`use_sim_time`)**: los nodos usan el reloj de Gazebo (`/clock`). Si la simulación va lenta (RTF < 1), todo va lento por igual y los tiempos siguen siendo coherentes.
- **Remapeo**: renombrar un tópico al lanzar un nodo, sin tocar su código. La ruta "cree" que publica en `/cmd_vel`, pero ROS lo entrega en `/cmd_vel_auto`.
- **Servicio**: comunicación pregunta → respuesta (como un botón con confirmación), a diferencia de un tópico, que es un flujo continuo. `Trigger` no lleva datos y responde `success` y `message`; `SetBool` lleva un `true`/`false`.
- **QoS *transient_local*** ("mensaje pegado"): el publicador guarda el último mensaje y se lo entrega a quien se suscriba después. Se usa en `/mode`, que solo se publica cuando cambia.
- **Doble llave**: una acción solo se ejecuta si dos condiciones independientes dicen "sí" a la vez. Aquí, volver a AUTO exige que el operador lo pida **y** que los sensores confirmen el camino libre. El humano decide *cuándo*; los sensores confirman que *es seguro*.
- **Launch por capas**: el launch del mundo solo levanta el ambiente; el launch del sistema lo incluye y agrega componentes, orquestadores y seguridad. Un solo comando para el sistema completo y cada archivo con una sola responsabilidad.

#### Mensaje `aruco_opencv_msgs/msg/ArucoDetection`

Mensaje que publica el nodo `aruco_opencv` cada vez que la cámara detecta uno o más marcadores, y que recibirá el nodo `inspector`. Se obtiene con `ros2 interface show aruco_opencv_msgs/msg/ArucoDetection`.

| Campo | Qué es | Para qué se usa |
|---|---|---|
| `header.stamp` | Hora de la imagen en la que se hizo la detección | Comprobar que la detección es posterior al paro del robot y no una lectura vieja |
| `header.frame_id` | Marco de coordenadas de la cámara | La pose del marcador está medida **desde la cámara**, no desde el robot ni desde el mundo |
| `markers[]` | Lista de marcadores detectados (puede haber varios en una imagen) | Recorrerla y quedarse con los ID conocidos |
| `marker_id` | Número del marcador (`uint16`) | Identificar el punto de control (`pc_<ID>` en el nombre de la foto) |
| `pose.position` | Posición del centro del marcador, en metros | Convención de cámara: **z = distancia hacia adelante**, x = derecha, y = abajo. Se compara con la distancia del ToF y se usa para H4 |
| `pose.orientation` | Orientación del marcador (cuaternión) | H4: conociendo la posición del marcador en el mundo, se calcula la posición del robot |
| `boards[]` | Tableros formados por varios marcadores | No se usan en este proyecto |

Los valores `0 0 0 1` que muestra `ros2 interface show` en la orientación son los valores por defecto (cuaternión identidad, "sin rotación"), no datos reales.

### Hitos

| # | Hito | Estado |
|---|---|---|
| 0 | Rama `paro-foto-decision` desde `main` (`0ee1fc1`, incluye la ruta de Tania) | ✅ |
| 1 | Instalar `twist_mux` y `aruco_opencv` | ✅ |
| 2 | Crear el paquete `colmibot_inspect` | ✅ |
| 3 | Nodo `tof_to_range` | ✅ |
| 4 | Nodo `safety_stop` | ✅ (umbral por sensor desde el paso 6) |
| 5 | Experimento de distancia de paro | ✅ parcial (0.1–0.4 m/s) |
| 6 | `mode_manager`, launch del sistema completo y conexión de la ruta | ✅ (PR #17) |
| 7 | Marcador ArUco en Gazebo e inspección en los puntos de control | ✅ marcadores, `aruco_opencv`, `alinear_aruco` e integración al launch completo, panel de operador y control PS en MANUAL (Elena) |
| 8 | Nodo `inspector` (foto, clasificación, decisión, alerta) | pendiente |

### Modificaciones

**Pasos 2–5**
- **Nuevo paquete** `src/colmibot_inspect` (ament_python).
- **`tof_to_range.py`**: un solo nodo para los 3 ToF. Por cada `LaserScan` publica un `Range` con el mínimo de los rayos válidos, `radiation_type = INFRARED`, `field_of_view = angle_max − angle_min` (0.4712 rad = 27°, igual que el VL53L1X), `min_range`/`max_range` del scan y el mismo `header`. Cualquier rayo `-inf` o menor que `range_min` → `-inf`; ningún rayo válido → `+inf`; `NaN` se ignora.
- **`safety_stop.py`**: freno entre `/cmd_vel_mux` y `/cmd_vel` (ver [3. Seguridad](#3-seguridad)).
- **`brake_test.py`**: experimento automático de frenado. Para cada velocidad (0.1–0.5 m/s, 3 corridas): retrocede hasta que el ToF central marca 1.2 m, espera, avanza a velocidad constante y registra la distancia del ToF al activarse el freno y al quedar quieto. Guarda `~/colmibot_logs/frenado.csv`. La v3 mantiene el rumbo con un control proporcional sobre el yaw de `/odom`, se realinea antes de cada corrida, limita la reversa a 2 m y marca como válidas solo las corridas disparadas por el ToF central.

**Paso 6**
- **`mode_manager.py`** (nuevo): interruptor AUTO/MANUAL, servicios, doble llave, paro de emergencia, registro CSV (ver [2. Orquestadores](#2-orquestadores)).
- **`safety_stop.py`**: parámetros nuevos `lateral_sensors` (`[left, right]`), `lateral_stop_distance` (0.20) y `lateral_resume_distance` (0.25); umbral por sensor.
- **`launch/colmibot_escenarioLab.launch.py`** (nuevo): incluye el mundo y lanza `tof_to_range`, `joy_node`, `play_station_turtle_controller` (→ `/cmd_vel_teleop`), `mode_manager`, `ruta_escenarioLab` (→ `/cmd_vel_auto`, solo con `ruta:=true`) y `safety_stop`. Argumentos: `ruta` (false), `obstaculos` (true), `persona_fija` (true).
- **`setup.py`**: ejecutable `mode_manager` e instalación de la carpeta `launch/`. **`package.xml`**: `std_srvs` y dependencias del launch (`launch`, `launch_ros`, `robot_description`, `colmibotbasics`, `joy`).
- **`robot_description/launch/gazebo_escenarioLab.launch.py`**: sin `joy_node` ni control PS (solo ambiente); argumento `persona_fija`.
- **`robot_description/worlds/persona_fija.sdf`** (nuevo): persona estática en (4.50, −0.25).
- **`robot_description/worlds/obstaculo_regreso.sdf`**: la caja pasa de x = 2.50 a 2.40.
- **`ruta_escenarioLab.py`**: sin cambios.

**Paso 7 (Elena)**
- **`colmibot_controller.py`** reemplaza a `play_station_turtle_controller` en el launch: mueve el robot solo mientras se mantiene X y publica en `/cmd_vel_teleop`. Se dejó solo con X y el stick porque los demás botones no llegan a ROS (ver limitaciones).
- **`panel_inspeccion.py`** (nuevo): panel de operador (Tkinter). Sus botones llaman a los servicios de `mode_manager` en lugar de usar botones del control. Cuenta las cajas por punto de control y las obstrucciones no contempladas en la ruta: una obstrucción es que `/safety/obstacle` se active en AUTO con la ruta en `GIRAR`, `PAUSA`, `AVANZAR` o `GIRAR_A_OBJETIVO`; si se reactiva menos de 2 s después de despejarse, es la misma.
- **`alinear_aruco.py`**: publica `/inspeccion/resultado` después de cada foto.
- **`ruta_escenarioLab.py`**: estado `INSPECCION` (llama a `/alinear_aruco/iniciar` y espera `LISTO` o `FALLO`) y publica `/ruta/estado`.
- **Launch:** argumentos `inspeccion`, `ver_cajas`, `panel` y `robot_simple`. Con `robot_simple` se crean los mismos obstáculos que con el robot completo, con *timers*.
- **`package.xml`:** `python3-tk` (`colmibotbasics`) y `aruco_opencv` (`colmibot_inspect`).

### Comandos para ejecución

#### Sistema completo (desde el paso 6)

En cada terminal, primero: `cd ~/Documents/colmibot_ws && source install/setup.bash`. Antes de lanzar, `pgrep -af "gz sim"` debe salir vacío.

```bash
# Compilar (después de un pull o de cambiar setup.py / package.xml / archivos nuevos)
colcon build --symlink-install
source install/setup.bash

# Validar los archivos editados antes de lanzar (ahorra esperar a Gazebo para encontrar un error de dedo)
python3 -m py_compile src/colmibot_inspect/colmibot_inspect/*.py src/colmibot_inspect/launch/*.py && echo OK
```

| Terminal | Para qué | Comando |
|---|---|---|
| T1 | Sistema completo | `export LIBGL_ALWAYS_SOFTWARE=1 && ros2 launch colmibot_inspect colmibot_escenarioLab.launch.py ruta:=true` |
| T2 | Tablero del modo | `ros2 topic echo /mode --qos-durability transient_local --qos-reliability reliable` |
| T3 | Teclado (para MANUAL) | `ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args -p speed:=0.1 -p turn:=0.5 -r cmd_vel:=/cmd_vel_teleop` |
| T4 | Operador: servicios y obstáculos | ver la tabla siguiente |

Variantes del launch: sin `ruta:=true` (manejo manual), `obstaculos:=false` (pasillo despejado), `persona_fija:=false` (persona que cruza con timers).

| Para… | Comando |
|---|---|
| Pasar a MANUAL | `ros2 service call /colmibot/request_manual std_srvs/srv/Trigger` |
| Volver a AUTO (doble llave) | `ros2 service call /colmibot/resume_auto std_srvs/srv/Trigger` |
| Paro de emergencia / liberarlo | `ros2 service call /colmibot/estop std_srvs/srv/SetBool "{data: true}"` / `"{data: false}"` (ojo: un espacio entre `SetBool` y las comillas) |
| Quitar la persona (simula al operador) | `ros2 run ros_gz_sim remove --ros-args -p world_name:=escenarioLab -p entity_name:=persona_fija` |
| Quitar la caja roja | `ros2 run ros_gz_sim remove --ros-args -p world_name:=escenarioLab -p entity_name:=obstaculo_regreso` |
| Ver el registro de modos | `tail -8 ~/colmibot_logs/modos.csv` |
| Ver solo los eventos clave del launch | `grep -E "Waypoint\|Tarea\|OBSTACULO\|Camino libre\|Modo" ~/.ros/log/latest/launch.log` |
| Revisar quién publica a las ruedas (solo `safety_stop`) | `ros2 topic info /cmd_vel -v \| grep -E "Node name\|Publisher count"` |
| Seguir la orden eslabón por eslabón | `ros2 topic echo /cmd_vel_auto --once --field linear.x` (luego `/cmd_vel_mux` y `/cmd_vel`) |
| Ver todo un nodo (subs, pubs, servicios) | `ros2 node info /mode_manager` |
| Grafo en vivo | `rqt_graph` ("Nodes/Topics (all)") |

Argumentos nuevos de `colmibot_escenarioLab.launch.py`:

| Argumento | Por defecto | Qué hace |
|---|---|---|
| `inspeccion` | `true` | Lanza `aruco_opencv`, `alinear_aruco` y `box_detector`; la ruta les cede el control en los puntos de control. Con `false`, la ruta espera 3 s como antes |
| `ver_cajas` | `true` | Abre las ventanas de `box_detector` con cada foto |
| `robot_simple` | `false` | Robot sin mallas (`gazebo_simple.launch.py mundo:=escenarioLab`) para la VM de Parallels, con la persona y la caja de regreso igual que el robot completo |
| `panel` | `true` | Abre el panel de operador |

```bash
ros2 launch colmibot_inspect colmibot_escenarioLab.launch.py ruta:=true                     # con inspección
ros2 launch colmibot_inspect colmibot_escenarioLab.launch.py ruta:=true inspeccion:=false   # como antes
ros2 launch colmibot_inspect colmibot_escenarioLab.launch.py ruta:=true robot_simple:=true  # VM Parallels
```

#### Pruebas por nodo (pasos 3–5, sin `mode_manager`)

Para probar el freno solo, con el mundo de pruebas. Aquí el teclado va directo a la entrada del freno (`/cmd_vel_mux`) porque no hay `mode_manager`.

| Terminal | Comando |
|---|---|
| 1. Simulación | `export LIBGL_ALWAYS_SOFTWARE=1 && ros2 launch robot_description gazebo_worP.launch.py` |
| 2. ToF → Range | `ros2 run colmibot_inspect tof_to_range --ros-args -p use_sim_time:=true` |
| 3. Freno | `ros2 run colmibot_inspect safety_stop --ros-args -p use_sim_time:=true` |
| 4. Teclado | `ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args -p speed:=0.1 -p turn:=0.5 -r cmd_vel:=/cmd_vel_mux` |

| Para ver… | Comando |
|---|---|
| Distancia de un ToF en vivo | `ros2 topic echo /tof/center/range --field range` (o `left`, `right`) |
| Si el freno está activo | `ros2 topic echo /safety/obstacle` |
| Probar el freno sin teclado (avance constante a 0.1 m/s) | `ros2 topic pub -r 20 /cmd_vel_mux geometry_msgs/msg/Twist "{linear: {x: 0.1}}"` |
| Freno con umbrales distintos | `ros2 run colmibot_inspect safety_stop --ros-args -p use_sim_time:=true -p stop_distance:=0.25 -p resume_distance:=0.30` |

> Con el teclado hay que **mantener presionada** la tecla: `teleop_twist_keyboard` publica una orden por pulsación y el sistema manda cero si no recibe órdenes en 0.5 s simulados ("pedal de hombre muerto").

### Resultados

#### `tof_to_range` (`prueba.sdf`, robot en su posición inicial (−1, 0) mirando a las cajas)

| Sensor | Ve | `range` | Comentario |
|---|---|---|---|
| Central | Cajas | 1.7515 m | Con el `LaserScan` se había medido 1.764 m. El mínimo de 9 rayos con ruido de ±5 mm queda ~1 cm por debajo: error hacia el lado seguro (frena un poco antes) |
| Izquierdo | Tarima | 2.434 m | Solo algunos rayos del cono la tocan; basta uno para que el mínimo sea un número |
| Derecho | Rescue Randy | 2.248 m | Coincide con la geometría: ~2.44 m al centro de Randy menos ~0.2 m de su cuerpo |

- Todos los campos del `Range` son correctos: `frame_id` = `tof_*_link`, `radiation_type` = 1 (INFRARED), `field_of_view` = 0.4712 rad, rango 0.04–4.0 m.
- **Frecuencia:** `/tof/center/scan` ≈ 7.6 Hz y `/tof/center/range` ≈ 6.8 Hz (reloj real), con huecos de hasta 0.4 s entre mensajes. El sensor está configurado a 20 Hz en tiempo simulado; la diferencia se debe a que la simulación iba a RTF ≈ 0.38, no al nodo.

#### `safety_stop` (prueba con teclado a 0.1 m/s hacia las cajas)

| Evento en el log | Significado |
|---|---|
| `OBSTACULO ... {'center': 'sin datos', 'left': 'sin datos', 'right': 'sin datos'}` al arrancar | El watchdog bloquea mientras no llegan lecturas de los ToF (falla segura); se libera ~1.6 s después |
| `OBSTACULO ... {'center': '0.279 m'}` | Primer frenado: la primera lectura por debajo de 0.28 m |
| `Camino libre` | Al retroceder, todos los ToF superan 0.33 m (histéresis) |
| `OBSTACULO ... {'center': '0.271 m'}` | Segundo frenado |

- El robot se detiene frente a las cajas y no vuelve a avanzar con `i`; girar y retroceder siguen permitidos.
- La lectura que dispara el freno varía (0.279 y 0.271 m) porque a 0.1 m/s el robot avanza ~5 mm entre lecturas, más el ruido de ±5 mm.

#### Experimento de frenado (`brake_test`, `prueba.sdf`, umbral 0.28 m)

Corridas válidas: 1–10 (la 11 se disparó con el ToF central a 0.304 m, es decir, por otro sensor; la 12 y la 13 se dispararon con el robot girado y se descartan; 0.5 m/s quedó sin medir).

| v (m/s) | Corridas | Lectura al disparar (m) | Distancia final (m) | Desv. est. final (cm) | **Sobrepaso = 0.28 − final (cm)** | v × 0.1 s (cm) |
|---|---|---|---|---|---|---|
| 0.1 | 3 | 0.272 | 0.270 | 0.5 | **1.0** | 1 |
| 0.2 | 3 | 0.264 | 0.254 | 0.1 | **2.7** | 2 |
| 0.3 | 3 | 0.265 | 0.247 | 1.0 | **3.3** | 3 |
| 0.4 | 1 | 0.274 | 0.243 | – | **3.7** | 4 |

- El **sobrepaso crece con la velocidad** y queda cerca de **v × 0.1 s**, es decir, unos **2 ciclos de 0.05 s** de retraso: uno porque el ToF mide cada 0.05 s y otro porque el freno decide cada 0.05 s.
- Para un margen mínimo M a velocidad v, el umbral debería ser ≥ M + v × 0.1 s (más el frenado físico en el robot real).
- No se observó deslizamiento: el DiffDrive de Gazebo detiene las ruedas en seco (sin límite de aceleración).
- **Velocidad recomendada: máximo 0.3 m/s en AUTO** (0.1–0.2 m/s en manual). Con el umbral de 0.28 m el robot queda a ≥ ~24.5 cm del obstáculo. `mode_manager` aplica estos límites (0.3 en AUTO, 0.2 en MANUAL). Las rutas de Tania ya los respetan (escenario 1: 0.14–0.30 m/s; escenario Lab: 0.10–0.25 m/s).
- **Hallazgo:** a 0.4–0.5 m/s los frenazos en seco desviaron el rumbo del robot hasta que un ToF lateral disparó el freno. La v3 de `brake_test` corrige el rumbo; queda pendiente repetir 0.4 y 0.5 m/s.

#### `mode_manager` con teclado (`escenarioLab`, sin ruta ni obstáculos)

| # | Prueba | Resultado |
|---|---|---|
| 1 | `/mode` al arrancar | `AUTO`, recibido tarde gracias a *transient_local* ✅ |
| 2 | En AUTO, mantener `i` en el teclado | El robot **no se mueve**: el teclado llega a la entrada desconectada y nadie publica en `/cmd_vel_auto` ✅ |
| 3 | `request_manual` y teclado con `speed:=0.5` | `AUTO -> MANUAL`; `/cmd_vel_mux` deja pasar **0.2** (recorte) ✅ |
| 4 | En MANUAL, avanzar hacia la pared | El freno actúa también en MANUAL (center 0.277 m, right 0.270 m); `resume_auto` → `success=False` (center 0.273, right 0.261) ✅ |
| 5 | De espaldas a la pared, `resume_auto` | `MANUAL -> AUTO` (doble llave OK) ✅ |
| 6 | `estop true` / `false` | Con el paro el teclado no mueve el robot; al liberarlo queda en MANUAL ✅ |
| 7 | `modos.csv` | 6 filas: `cambio_modo` ×3, `resume_rechazado`, `estop_on`, `estop_off`. `tiempo_manual_s` = 629.6 s simulados. Con las horas reales: RTF ≈ 0.41 ✅ |

#### Recorrido completo (`escenarioLab`, `ruta:=true`, con obstáculos)

Eventos del log (`launch.log`) en orden:

| Momento | Log | Resultado |
|---|---|---|
| Persona en x = 4.5 | `OBSTACULO center 0.258 m` → `AUTO -> MANUAL (regla temporal)` → `remove persona_fija` → `resume_auto: MANUAL -> AUTO` | ✅ |
| Poste gris 2 | Sin frenado (umbral lateral 0.20 m) | ✅ (antes: falso positivo con right = 0.272 m) |
| Punto de control 2 | `Waypoint 2 alcanzado en (3.03, -0.25)` → `Camara apuntando a (3.0, 0.35). Ejecutando tarea (3.0s)` → `Tarea completada` | ✅ (antes de la regla nueva, se cortaba a media maniobra) |
| Caja roja (2.40) | `Alineado (IMU) hacia WP 3` → **al empezar a avanzar**: `OBSTACULO center 0.277 m` → `AUTO -> MANUAL` | ✅ |
| Rodeo manual | El operador rodea la caja por el lado libre con el teclado, la deja ~30 cm detrás y llama `resume_auto` | La ruta se realinea sola hacia el waypoint 3 y continúa ✅ |

- Retraso entre el freno y el paso a MANUAL: ~0.5 s simulados (`obstacle_hold`), ~1.7 s reales con RTF ≈ 0.35.
- Con render por software, la persona creada después de abrir Gazebo **no se dibujó**, aunque existía y los ToF la detectaron (aparece en el *Entity Tree*).

### Problemas, soluciones y limitaciones

#### Problemas y soluciones

**Pasos 1–5**
- **`git pull`: "Could not resolve hostname github.com"**: la VM perdió la red o el DNS. Diagnóstico con `ping -c 3 8.8.8.8` y `ping -c 3 github.com`; solución con `nmcli networking off && nmcli networking on`, desconectando y conectando el cable en VirtualBox (Dispositivos → Red) o con `sudo systemctl restart systemd-resolved`.
- **`apt install` parecía trabado en "Setting up ros-jazzy-aruco-opencv"**: solo tardaba en terminar la configuración. Esperar; si de verdad se traba, `sudo dpkg --configure -a`.
- **El robot no frenaba y llegó hasta las cajas**: el teclado se lanzó sin el remapeo y publicaba directo en `/cmd_vel`, junto con `safety_stop`. Los dos "se peleaban". Solución: remapear y verificar con `ros2 topic info` que **solo `safety_stop`** publica a los motores. Lección: en `/cmd_vel` debe haber un único publicador.
- **`ros2 node list` no mostraba `brake_test`** aunque estaba corriendo: el *daemon* de ROS 2 estaba desactualizado. Solución: `ros2 daemon stop && ros2 daemon start`.
- **`ModuleNotFoundError: No module named 'colmibot_imspect'`**: error de dedo en `setup.py`. En un *traceback*, la última línea dice la causa. Con `--symlink-install` un archivo `.py` **nuevo** requiere volver a compilar.
- **El experimento se quedó en AVANZAR sin mover el robot**: se reinició Gazebo sin reiniciar `safety_stop`; el reloj simulado volvió a 0. Solución: **al reiniciar Gazebo, reiniciar todos los nodos con `use_sim_time`**.
- **`brake_test` v1 retrocedió sin parar** (el ToF central pasó a `+inf`): la v2 limita la reversa a 2 m.
- **El robot se desvió a 0.4–0.5 m/s** y el freno se disparó por un ToF lateral: la v3 mantiene el rumbo.
- **Frecuencia baja de los ToF**: es la carga de la VM (RTF bajo), no el nodo. Por eso todo usa `use_sim_time:=true`.

**Paso 6**
- **`mode_manager` y `safety_stop` no aparecían en `ros2 node list`**: las terminales se abrieron antes del `colcon build` y su `source` no conocía el ejecutable nuevo. `colcon build` se hace una vez, pero `source install/setup.bash` vale **solo en la terminal donde se corre**; tras cada build, las terminales abiertas deben repetirlo.
- **`ros2 topic echo /mode --qos-durability transient_local` se quedaba esperando**: con cualquier opción `--qos-*`, `echo` usa el perfil `sensor_data` (*best effort*), y un suscriptor *best effort* no recibe el mensaje guardado de un publicador *transient_local*. Solución: agregar `--qos-reliability reliable`.
- **`The passed service type is invalid`** al llamar `estop`: faltaba un espacio entre `SetBool` y `"{data: true}"`.
- **Con `ruta:=true` olvidado el robot no se movía**: el launch arranca sin ruta por defecto (para manejar a mano). AUTO sin ruta = cero.
- **Al lanzar todo junto, el robot pasaba a MANUAL al arrancar**: los ToF tardan en mandar datos, `safety_stop` reporta "sin datos" (obstáculo, correcto para el freno) y la regla temporal lo tomaba como obstáculo real. Solución: la regla solo se "arma" tras recibir lecturas de los 3 ToF.
- **Frenado falso junto al poste gris 2**: el ToF derecho (a 30°) ve la cara del poste de lado, a 0.272 m. Solución: umbral lateral de 0.20 m.
- **La persona que cruza se iba antes de que llegara el robot**: los `TimerAction` del launch usan **reloj real**, y con la simulación a ~0.4× el robot recorre mucho menos de lo esperado. Solución: `persona_fija`, que se queda hasta que el operador la quita (no depende del RTF).
- **El robot pasaba a MANUAL a media maniobra en el punto de control 2**: la regla "obstáculo > 0.5 s → MANUAL" no distinguía entre *querer avanzar y no poder* y *girar con algo cerca*. Solución: exigir además que la ruta pida avanzar. Ver también la limitación de objetos cerca de un punto de control.
- **Archivos dañados al copiar y pegar** (el código de `mode_manager` dentro del launch, `***` en la línea 2, XML duplicado en `persona_fija.sdf`, `Error parsing XML ... Line number=63`): pegar bloques largos en la terminal o entre pestañas de VS Code falla fácil. Soluciones: descargar archivos completos en lugar de pegar, editar por número de línea solo cambios pequeños y validar antes de lanzar con `python3 -m py_compile ... && echo OK` (y `python3 -c "import xml.dom.minidom as m; m.parse('archivo.sdf')"` para XML). Con Gazebo tardando minutos en abrir, encontrar el error antes ahorra mucho tiempo.

**Paso 7**
- **Cuadrado y Círculo del control PS no hacían nada**: `ros2 topic echo /joy` solo mostraba cambios en X y en el stick. Solución: el control quedó solo con X + stick, y "Volver a AUTO", "Pasar a MANUAL" y "Paro" se movieron al panel de operador.

#### Limitaciones

- **Objetos cerca de un punto de control.** Si un objeto queda muy cerca de un punto de control (a menos de ~40 cm antes de donde el robot debe detenerse a inspeccionar), el sistema de seguridad detiene al robot unos centímetros antes de llegar. El robot no corre riesgo de chocar, pero puede saltarse la inspección y pedir ayuda al operador, y que ocurra o no varía entre corridas. Por eso, el pasillo frente a cada punto de control (postes con ArUco) debe mantenerse despejado; en planta esto se traduce en una regla operativa de "zona libre" frente a cada estación de inspección.

  *Detalle técnico:* el freno detiene al robot cuando su centro está a 0.095 m (posición del ToF) + 0.28 m del objeto, y la ruta da el punto por alcanzado solo dentro de ±0.035 m del waypoint. Si la cara del objeto está a menos de 0.095 + 0.28 − 0.035 = **0.34 m** del waypoint, en la dirección de llegada, el freno actúa antes de la meta y el resultado depende del deslizamiento del frenado (0–2.5 cm). Con la caja en x = 2.50 (cara a 0.325 m del punto 2) el robot llegó por suerte; con x = 2.40 (0.425 m) primero llega, hace la TAREA y después se topa con la caja. **Margen recomendado: ≥ 0.40 m.**

  ![Riesgo de un obstáculo junto al punto de control 2](docs/img/riesgo_caja_punto2.png)

- **Puntos ciegos:** los ToF solo cubren el frente (conos de 27° en 0° y ±30°): de 43° a 90° de cada lado y atrás no ven. Al rodear un obstáculo en MANUAL, una vez que queda detrás o muy de lado ya no lo detectan.
- Los ToF van a 7.5 cm de altura: no detectan objetos sin altura (el derrame).
- El **mínimo de 9 rayos** sesga la distancia ~1 cm hacia abajo por el ruido (hacia el lado seguro).
- El `gpu_lidar` ve la **malla visual** de los objetos, no su colisión.
- Con la VM cargada, la simulación corre a ~0.3–0.4× tiempo real; los tiempos en reloj real no son representativos, y los `TimerAction` de los launch (reloj real) no coinciden con el avance del robot.
- `cmd_timeout` / `source_timeout`: con el teclado hay que mantener la tecla (pedal de hombre muerto). El control PS y la ruta publican a 20 Hz y no se ven afectados.
- **Medición del experimento:** las columnas `avance_tras_disparo` y `v_real_disparo` de `brake_test` salieron en 0.0 y no se usan; la métrica válida es la distancia final del ToF. Pendiente: revisar si `/odom` reporta `twist` (relevante para H1).
- Si `safety_stop` se cae, el DiffDrive de Gazebo sigue con la última orden. En el robot real, el ESP32 debe tener su propio timeout.
- El detector de color no distingue cajas, tarimas y la persona geométrica; por eso el ArUco es el que decide.
- **La regla temporal de MANUAL** usa la intención de la ruta (`linear.x > 0`); un obstáculo que aparece mientras el robot gira no pide ayuda hasta que la ruta intenta avanzar. Es intencional: el freno sigue protegiendo.
- **Cada maniobra manual suma error a la odometría** (la ruta usa *dead reckoning*); justo lo que H4 busca corregir con ArUco.
- `tiempo_manual_s` del registro está en segundos simulados; para la tesis se reportan también las horas reales (`hora_real`).
- **Retroceso sin sensores:** para la foto, el robot retrocede ~0.85 m y los ToF solo miran al frente. La zona detrás de cada punto de control debe estar libre (en planta: "zona libre" de ≥ 1.3 m frente a cada estación).
- **Inspección en MANUAL:** si `mode_manager` pasa a MANUAL a media inspección, `alinear_aruco` queda esperando (sus órdenes no pasan) y la ruta sigue después de 300 s de reloj real.
- **El regreso depende de la odometría:** el deslizamiento de las llantas puede dejar al robot a unos cm del punto inicial; la ruta lo compensa porque sigue integrando su posición durante la inspección.
- **Robot completo en la VM:** con render por software, las mallas pesadas del URDF completo (p. ej. `CLM_StepUp_XL4015` con 278 000 triángulos) aparecen en la cámara como picos grises que tapan las cajas. En Parallels usar `robot_simple:=true`.
- **Solo X y el stick del control PS llegan a ROS.** Se intentó usar Cuadrado (volver a AUTO) y Círculo (pasar a MANUAL), pero en `ros2 topic echo /joy` solo cambiaban `buttons[0]` (X) y los ejes del stick; los demás botones no se reflejaban. Por eso `colmibot_controller` se dejó solo con X + stick (mover mientras se mantiene X) y las acciones de modo se pasaron a botones del **panel de operador** (`panel_inspeccion`), que llaman a los servicios de `mode_manager`. Pendiente: probar el control con otro cable/conexión o fuera de la VM para saber si es el control o el mapeo del driver.
- **Obstrucciones en el panel:** el panel no sabe qué ToF detectó el objeto (`/safety/obstacle` es solo un `Bool`), y los conteos de cajas y obstrucciones se pierden al cerrarlo (todavía no se guardan en un CSV).

### Preguntas abiertas para el equipo

Cambios propuestos que dependen del trabajo de otros integrantes o que se dejaron para el final de la fase.

#### Resueltas en el paso 6
- **Ruta → `/cmd_vel_auto`, pausa en MANUAL y `/safety/obstacle` (Tania, preguntas 1–3):** resuelto sin cambiar `ruta_escenarioLab.py`: el launch completo la remapea y `mode_manager` decide si sus órdenes pasan. La pausa sale sola por ser de lazo cerrado.
- **Puntos de control en la ruta (Tania, pregunta 4):** `ruta_escenarioLab` ya los tiene (`objetivo_xy`, `ticks`: GIRAR_A_OBJETIVO + TAREA).
- **Umbral por sensor (equipo):** aplicado: central 0.28/0.33 m, laterales 0.20/0.25 m.
- **Paro por obstáculo → MANUAL (equipo):** sí, pero solo cuando la ruta quiere avanzar y no puede.
- **Control PS en el launch de `escenarioLab` (equipo):** va a `/cmd_vel_teleop` desde el launch completo.

#### Acuerdos con Elena (respuestas del PR #16)
1. **Rango de color:** el detector es una heurística de color y forma: describe lo detectado en la alerta (cuántas cajas, dónde) y **el ArUco decide**.
2. **Integración:** `detect_boxes()` se usará como librería desde el `inspector`, sin modificar su nodo.
3. **Botones del control PS:** **X** (mantener) para moverse en MANUAL, **Cuadrado** para pedir volver a AUTO (`resume_auto`), **Círculo** para el paro de emergencia (`estop`, siempre activo). Confirmar los índices con `ros2 topic echo /joy` antes de fijarlos.


#### Respuestas de Tania (integración `escenario1`)

1. **Cambio en el launch:** De acuerdo. Se mantuvo exactamente la misma arquitectura por capas en `escenario1`: `gazebo_escenario1.launch.py` levanta únicamente el ambiente y `colmibot_escenario1.launch.py` orquesta el sistema completo (ruta, obstáculos dinámicos, 3 ArUco, freno, modos y panel de operador)[cite: 14, 15].
2. **Margen libre en obstáculos ($\ge 0.40\text{ m}$):** De acuerdo. En `escenario1` también se respetó este criterio ubicando las cajas rojas dinámicas en los tramos centrales de los pasillos (lejos de las estaciones de inspección) y configurando `target_distance: 0.90 m` para evitar que el borde sobresaliente de las tarimas dispare `safety_stop`[cite: 14, 15].
3. **Disparador por posición en lugar de `TimerAction`:** En `escenario1` ya se implementó así mediante `obstaculos_escenario1.py`, que suscribe a `/odom` e `/imu` y crea o elimina las cajas rojas según la posición del robot en el mapa (independiente del RTF de la simulación); podemos replicar este mismo esquema en `escenarioLab`[cite: 14, 15].
4. **Publicador `/ruta/estado` para el `inspector`:** Ya quedó implementado con QoS `transient_local` (publicando `"<ESTADO> wp=<N>"`) tanto en `ruta_escenarioLab.py` como en `ruta_escenario1.py`, listo para integrarse con el nodo `inspector` en el paso 8[cite: 14, 15].
5. **Ubicación y altura de los ArUco en `escenario1.sdf`:** Ya quedaron integrados 3 marcadores (`DICT_4X4_50`, placa de $16 \times 16\text{ cm}$, código de $10 \times 10\text{ cm}$) centrados sobre la caja inferior central (`b2`) a una altura de **$Z = 0.225\text{ m}$**[cite: 14]:
   - `aruco_0` (`ID 0`) en `grupo_sup_4` — pose `(0.55, 4.348, 0.225)`, orientado hacia $-Y$.
   - `aruco_1` (`ID 1`) en `grupo_isla1_2` — pose `(-4.348, -1.20, 0.225)`, orientado hacia $+X$ (pasillo central).
   - `aruco_2` (`ID 2`) en `grupo_inf_4` — pose `(0.80, -4.348, 0.225)`, orientado hacia $+Y$.
   - *(Adicionalmente, en `WP 9` `(-0.10, 0.00)` el robot gira hacia $+X$ para tomar una foto sin ArUco de la zona de empaquetamiento).*
6. **`wheel_separation`:** El valor correcto para la cinemática diferencial es **$0.174\text{ m}$**, ya que corresponde a la distancia **centro a centro** entre los planos medios de ambas llantas (`CLM_Llanta60mmD_1` y `CLM_Llanta60mmD_2`) medida entre sus *joints* en el CAD/URDF[cite: 15]. El rango `~0.178–0.186 m` corresponde al ancho exterior contando el grosor completo de las llantas y mazas; además, como las rutas leen el rumbo (`yaw`) directamente de `/imu` y usan `/odom` solo para desplazamiento lineal ($\Delta d$), esa variación no introduce deriva angular[cite: 15].


#### Para Elena
1. **Botones en el código:** ¿agregamos a `play_station_turtle_controller` (o a un nodo pequeño) que Cuadrado llame `/colmibot/resume_auto` y Círculo `/colmibot/estop`?
2. **Paso 7:** integrar `aruco.launch.py` al launch completo y revisar `alinear_aruco.py` para H4. ¿Lo vemos juntos?

#### Para todo el equipo
1. **Puntos ciegos:** los ToF no cubren de 43° a 90° de cada lado ni atrás. ¿Lo aceptamos como limitación de la v1?
2. **Control PS en `gazebo_worP.launch.py` y `gazebo_escenario1.launch.py`:** siguen publicando en `/cmd_vel` y se brincarían el freno con un control conectado. ¿Les hacemos un launch completo como el de `escenarioLab`?
3. **Repetir el experimento a 0.4 y 0.5 m/s** con `brake_test` v3 y con `max_linear_acceleration` en el DiffDrive para parecerse a los Pololu reales.
