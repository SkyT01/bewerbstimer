#!/bin/bash
# cd /home/pi/pywork/JAVA/Timer_V1.2
# sudo java -classpath '.:classes:*:classes:/opt/pi4j/lib/*' MyTimer

cd /home/pi/pywork/NODE

sudo node server.js &

firefox localhost:8080
