#!/bin/bash
while true; do 
echo "####################################"
echo " 1.) if bash script runned"
echo " 2.) if python script for attendance is running"
echo " 3.) exit "
echo "###########################################"
read -p "choose number:" num

case $num in 
	1) ps aux | grep run.sh;;
	2) ps aux | grep nrattendancesys.py;;
	3) exit 0;;
esac
echo 
done


