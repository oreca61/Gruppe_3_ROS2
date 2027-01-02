# Projektdokumentation: ROS-2-Robotersteuerung und Kartierung

Team: Talha Zengin, Kenan Pipic, Emir Alici, Muhammet  · Stand: 31.12.2026

> **Stand des Codes:** Gute Fortschritte gemacht und von der Theorie sieht es korrekt aus. + 

## 1. Architektur


## 2. Nodes, Topics und Schnittstellen

### Nodes

| Node | Datei / Paket | Aufgabe |
| --- | --- | --- |
| `motor_controller` | `Motorstrg.py` | Begrenzt Fahrbefehle, stoppt bei Hindernissen und ausbleibenden Befehlen |
| `SLAM` | `SLAM.py` | Empfängt die Karte und prüft periodisch, ob sie sich geändert hat. Berechnet selbst kein SLAM |
| `slam_toolbox` | externes Paket | Erstellt die Karte und schätzt die Position |
| `lidar_monitor` | `lidar_monitor.py`| Zeigt die Anzahl gültiger LiDAR-Messpunkte, den Abstand und den Winkel zum nächsten Objekt, die Abstände in vier Richtungen und die gefahrene Strecke im Terminal an.|
| `camera_viewer` | `camera_viewer.py` | Zeigt einmal pro Sekunde ein Kamerabild an und ermöglicht das Speichern des aktuellen Bildes per Tastendruck|
| `keyboard_teleop`| `keyboard_teleop` | Ermöglicht es dem Roboter durch Tasteninputs zu fahren |

### Topics

| Topic | Typ | Von → nach |
| --- | --- | --- |
| `/cmd_vel_key` | `geometry_msgs/Twist` | `keyboard_teleop` → `motor_controller` |
| `/scan` | `sensor_msgs/LaserScan` | Lidar → `motor_controller`, `slam_toolbox`, `lidar_monitor` |
| `/cmd_vel` | `geometry_msgs/TwistStamped` | `motor_controller` → Antrieb |
| `/map` | `nav_msgs/OccupancyGrid` | `slam_toolbox` → `SLAM` |
| `/tf`, `/tf_static` | `tf2_msgs/TFMessage` | Roboter, `slam_toolbox` → `slam_toolbox`, RViz |
| `/odom` | `nav_msgs/Odometry` | Roboter → `lidar_monitor` |
| `/camera/image_raw` | `sensor_msgs/Image` | Kamera → `camera_viewer` |



### Parameter

| Node | Parameter | Standard | Bedeutung |
| --- | --- | --- | --- |
| `motor_controller` | `max_lin` | 0.22 | Maximale Lineargeschwindigkeit (m/s) |
| `motor_controller` | `max_ang` | 2.84 | Maximale Drehgeschwindigkeit (rad/s) |
| `motor_controller` | `timeout` | 0.5 | Stopp, wenn so lange kein Befehl kommt (s) |
| `motor_controller` | `sec_distance` | 0.25 | Sicherheitsabstand nach vorne, ab Lidar gemessen (m) |
| `SLAM` | `save_interval_sec` | 30.0 | Prüfintervall der Karte (s) |
| `camera_viewer` | `image_topic` | `/camera/image_raw` | Über welche Schnittstelle das Bild empfangen werden soll|
| `camera_viewer` | `image_type` | `Image` | Bildtyp (Image oder CompressedImage) |
|`keyboard_teleop`| `linear_speed` | 0.15 | Startgeschwindigkeit in m/s|
|`keyboard_teleop`| `angular_speed` | 1.0 | Drehgeschwindigkeit in rad/s|


### TF-Frames

--

## 3. API des Backends

# Bitte Ausfüllen

## 4. Kartenalgorithmus und SLAM

### Baseline-Kartenalgorithmus

# Der Bre der Kartierung gemacht hat das ausfüllen

### SLAM-Konfiguration

Das eigendliche SLAM wird von der Toolbox übernommen

### Loop Closure

Das befindet sich im Toolbox.



## 5. Testprotokoll


| Nr. | Test und erwartetes Ergebnis | Simulation: Datum, Ergebnis |
| --- | --- | --- | 
| T1 | Beide Lidar  und Motorstrg Nodes starten ohne Fehler | 17.11 ERFOLG |  
| T2 | Vorwärts, rückwärts und Drehen folgen der Tastatur | 17.11 ERFOLG | 
| T3 | Vor Hindernis sind Drehen und Rückwärtsfahren möglich | 17.11 ERFOLG |  
| T4 | Lidar gibt richtige Daten aus | 01.01 ERFOLG |  
| T5 | Hinderniss-stop bei Motorstrg funtioniert | 01.01 ERFOLG |    


## 6. Aufgabenverteilung

| Name | Aufgabenbereich | Konkrete Beiträge |
| --- | --- | --- |
| Muhammet Altuntas | Motorsteuerung | -- |
| Muahmmet Altuntas | SLAM | -- |
| Kenan Pipic | Lidar Daten |--|
| Kenan Pipic | Kammera Integration |--|
| Emir Alici | Tastatursteuerung |--|
| Emir Alici | Karte zeichnen |--|

## 7. Reflexion

### Was hat funktioniert?

Motorstrg, Lidar funktionieren genau wie sie sollten

### Was hat nicht funktioniert?
1.
    **Fehler**:
    Bei Der SLAM.py Datei funktionierte die Lamda Funktion nicht was nochmals Zeit gekostet hat.

    **Lösung**:
    Eine kleine Methode eingebaut

2. **Fehler**:
    Main bei Motorstrg.py

    **Lösung**:
    Von vorne Angefangen und gefixt

3. **Fehler**:
    Simulation funktioniert nicht 

    **Lösung**:
    Von neu installiert mit hilfen von KI

### Was würden wir verbessern?

+ Bei SLAM.py statt 30 sek immer nach veränderungen nachzuschauen es so zu sagen "Abonieren" ohne dass man in einem intervall es kontollieren muss

## 8. Bekannte Fehler im aktuellen Code

+ --

