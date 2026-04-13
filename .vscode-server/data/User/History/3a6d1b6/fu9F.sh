#!/bin/bash
#echo "starting NFC Readers"
#pcsc_scan

echo "GETTING INTO ENVIRONMENT"
source ~/myenv/bin/activate

echo "CODE EXECTURED AND READY TO SCAN ID.. "
#python fast.py
python multiple.py
#python nodb.py


