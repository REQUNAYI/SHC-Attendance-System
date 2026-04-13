#!/bin/bash

EMAIL_SENT=0  # Flag to prevent duplicate emails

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
output=$(timeout 5s pcsc_scan)
echo "PCSC Output: $output"  # Debug line to show the output of pcsc_scan
reader_count=$(echo "$output" | grep -c "Reader")

echo "Reader count: $reader_count"  # Debug line to show reader count

# Check if one or two readers are detected
if [[ $reader_count -ge 1 && $EMAIL_SENT -eq 0 ]]; then
    echo "$reader_count reader(s) detected. Sending email..."

    # Send an email based on the number of readers
    if [[ $reader_count -eq 1 ]]; then
        echo "Only one NFC reader is connected." | mail -s "One NFC Reader Online" nrequena@shc.edu.bz
    elif [[ $reader_count -eq 2 ]]; then
        echo "Both NFC readers are connected and operational." | mail -s "Both NFC Readers Online" nrequena@shc.edu.bz
    fi

    if [[ $? -eq 0 ]]; then
        echo "Email sent successfully."
        EMAIL_SENT=1  # Prevent multiple emails for the same condition
    else
        echo "Failed to send email."
    fi

    # Now run the script AFTER the email is sent
    echo "Running script ./run_me_plz.sh"
    ./run_me_plz.sh

    if [[ $? -eq 0 ]]; then
        echo "Script ran successfully."
    else
        echo "Error running the script."
    fi
# Reset flag if no readers are detected or the condition changes (to send email again later)
elif [[ $reader_count -eq 0 && $EMAIL_SENT -eq 1 ]]; then
    EMAIL_SENT=0  # Reset flag so email will be sent again when readers are detected
    echo "No readers detected. Email flag reset."
fi
