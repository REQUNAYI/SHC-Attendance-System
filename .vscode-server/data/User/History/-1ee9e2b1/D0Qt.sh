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
reader_count=$(echo "$output" | grep -c "Reader")

# Check if one or two readers are detected
if [[ $reader_count -ge 1 && $EMAIL_SENT -eq 0 ]]; then
    echo "$reader_count reader(s) detected. Sending email..."

    # Prepare the email content
    if [[ $reader_count -eq 1 ]]; then
        EMAIL_SUBJECT="One NFC Reader Online"
        EMAIL_BODY="Only one NFC reader is connected."
    elif [[ $reader_count -ge 2 ]]; then
        EMAIL_SUBJECT="Both NFC Readers Online"
        EMAIL_BODY="Both NFC readers are connected and operational."
    fi

    # Send email using sendmail
    echo -e "Subject: $EMAIL_SUBJECT\n\n$EMAIL_BODY" | sendmail nrequena@shc.edu.bz

    if [[ $? -eq 0 ]]; then
        echo "Email sent successfully."
        EMAIL_SENT=1  # Prevent multiple emails for the same condition

        # Now run the script AFTER the email is sent
        ./run_me_plz.sh  # No logging, no redirect

        if [[ $? -eq 0 ]]; then
            echo "Script ran successfully."
        else
            echo "Error running the script."
        fi
    else
        echo "Failed to send email."
    fi
# Reset flag if no readers are detected or the condition changes (to send email again later)
elif [[ $reader_count -eq 0 && $EMAIL_SENT -eq 1 ]]; then
    EMAIL_SENT=0  # Reset flag so email will be sent again when readers are detected
    echo "No readers detected. Email flag reset."
fi
