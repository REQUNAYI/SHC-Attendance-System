#!/bin/bash
# @Nayib Requena
# NFC Reader Monitoring & Attendance Script

EMAIL_FLAG_FILE="/tmp/nfc_email_sent.flag"

echo "Starting NFC reader monitoring..."

# Ensure pcscd is running
echo "Starting pcscd service..."
sudo systemctl start pcscd

if ! sudo systemctl is-active --quiet pcscd; then
    echo "Error: pcscd service failed to start."
    exit 1
else
    echo "pcscd service started successfully."
fi

# Run pcsc_scan with a timeout
output=$(timeout 10s pcsc_scan)
reader_count=$(echo "$output" | grep -c "Reader")

# Load persistent email flag
if [[ -f $EMAIL_FLAG_FILE ]]; then
    EMAIL_SENT=1
else
    EMAIL_SENT=0
fi

# Check readers and send email if needed
if [[ $reader_count -ge 1 && $EMAIL_SENT -eq 0 ]]; then
    echo "$reader_count reader(s) detected. Sending email..."

    case $reader_count in
        1) EMAIL_SUBJECT="One NFC Reader Online From Front Gate Attendance Pi"
           EMAIL_BODY="Only one NFC reader is connected and operational from Front Gate Attendance Pi.";;
        2) EMAIL_SUBJECT="Two NFC Readers Online From Front Gate Attendance Pi"
           EMAIL_BODY="Two NFC readers are connected and operational from Front Gate Attendance Pi.";;
        3) EMAIL_SUBJECT="Three NFC Readers Online From Front Gate Attendance Pi"
           EMAIL_BODY="Three NFC readers are connected and operational from Front Gate Attendance Pi.";;
        4) EMAIL_SUBJECT="All Four NFC Readers Online From Front Gate Attendance Pi"
           EMAIL_BODY="All four NFC readers are connected and operational from Front Gate Attendance Pi.";;
        *) EMAIL_SUBJECT="?? Unexpected NFC Reader Count"
           EMAIL_BODY="There are $reader_count NFC readers connected. Please check.";;
    esac

    # Send email
    echo -e "$EMAIL_BODY" | mail -s "$EMAIL_SUBJECT" nrequena@shc.edu.bz

    if [[ $? -eq 0 ]]; then
        echo "Email sent successfully."
        touch $EMAIL_FLAG_FILE  # Persist flag

        # Activate virtual environment
        echo "Activating Python environment..."
        source ~/myenv/bin/activate

        # Check if Python script is already running
        if pgrep -f nrattendancesys.py > /dev/null; then
            echo "nrattendancesys.py already running. Exiting."
            exit 1
        fi

        # Run the Python script
        echo "Running attendance script..."
        ~/myenv/bin/python ~/nrattendancesys.py

        if [[ $? -eq 0 ]]; then
            echo "Attendance script ran successfully."
        else
            echo "Error running the attendance script."
        fi

    else
        echo "Failed to send email."
    fi

# Reset flag if no readers are detected
elif [[ $reader_count -eq 0 && $EMAIL_SENT -eq 1 ]]; then
    rm -f $EMAIL_FLAG_FILE
    echo "No readers detected. Email flag reset."
fi
