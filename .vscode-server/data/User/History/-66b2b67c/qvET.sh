# #!/bin/bash

# EMAIL_SENT=0  # Flag to prevent duplicate emails

# echo "Starting NFC reader monitoring..."

# # Ensure pcscd is running
# echo "Starting pcscd service..."
# sudo systemctl start pcscd

# if ! sudo systemctl is-active --quiet pcscd; then
#     echo "Error: pcscd service failed to start."
#     exit 1
# else
#     echo "pcscd service started successfully."
# fi

# while true; do
#     # Run pcsc_scan with a timeout
#     output=$(timeout 5s pcsc_scan)
#     reader_count=$(echo "$output" | grep -c "Reader")

#     # Check if no readers are detected
#     if [[ $reader_count -eq 0 && $EMAIL_SENT -eq 0 ]]; then
#         echo "No readers detected. Sending email..."
#         echo "No NFC readers are connected." | mail -s "NFC Readers Offline" nrequena@shc.edu.bz

#         if [[ $? -eq 0 ]]; then
#             echo "Email sent successfully."
#             EMAIL_SENT=1  # Prevent multiple emails for the same condition
#         else
#             echo "Failed to send email."
#         fi
#     # Check if only one reader is detected
#     elif [[ $reader_count -eq 1 && $EMAIL_SENT -eq 0 ]]; then
#         echo "One reader detected. Sending email..."
#         echo "Only one NFC reader is connected." | mail -s "One NFC Reader Online" nrequena@shc.edu.bz

#         if [[ $? -eq 0 ]]; then
#             echo "Email sent successfully."
#             EMAIL_SENT=1  # Prevent multiple emails for the same condition
#         else
#             echo "Failed to send email."
#         fi
#     # Check if both readers are detected
#     elif [[ $reader_count -ge 2 && $EMAIL_SENT -eq 0 ]]; then
#         echo "Two readers detected. Sending email..."
#         echo "Both NFC readers are connected and operational." | mail -s "Both NFC Readers Online" nrequena@shc.edu.bz

#         if [[ $? -eq 0 ]]; then
#             echo "Email sent successfully."
#             EMAIL_SENT=1  # Prevent multiple emails for the same condition

#             # Now run the script AFTER the email is sent
#             echo "Running script..."
#             ./run_me_plz.sh
#         else
#             echo "Failed to send email."
#         fi
#     elif [[ $reader_count -lt 2 ]]; then
#         EMAIL_SENT=0  # Reset flag when readers disconnect
#     fi

#     sleep 10  # Adjust check interval as needed
# done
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

while true; do
    # Run pcsc_scan with a timeout
    output=$(timeout 5s pcsc_scan)
    reader_count=$(echo "$output" | grep -c "Reader")

    # Check if no readers are detected
    if [[ $reader_count -eq 0 && $EMAIL_SENT -eq 0 ]]; then
        echo "No readers detected. Sending email..."
        echo "No NFC readers are connected." | mail -s "NFC Readers Offline" nrequena@shc.edu.bz

        if [[ $? -eq 0 ]]; then
            echo "Email sent successfully."
            EMAIL_SENT=1  # Prevent multiple emails for the same condition
        else
            echo "Failed to send email."
        fi
    # Check if only one reader is detected
    elif [[ $reader_count -eq 1 && $EMAIL_SENT -eq 0 ]]; then
        echo "One reader detected. Sending email..."
        echo "Only one NFC reader is connected." | mail -s "One NFC Reader Online" nrequena@shc.edu.bz

        if [[ $? -eq 0 ]]; then
            echo "Email sent successfully."
            EMAIL_SENT=1  # Prevent multiple emails for the same condition
        else
            echo "Failed to send email."
        fi
    # Check if both readers are detected
    elif [[ $reader_count -ge 2 && $EMAIL_SENT -eq 0 ]]; then
        echo "Two readers detected. Sending email..."

        # Send an email
        echo "Both NFC readers are connected and operational." | mail -s "Both NFC Readers Online" nrequena@shc.edu.bz

        if [[ $? -eq 0 ]]; then
            echo "Email sent successfully."
            EMAIL_SENT=1  # Prevent multiple emails for the same condition

            # Now run the script AFTER the email is sent
            echo "Running script..."
            ./run_me_plz.sh >> run_me_plz.log 2>&1  # Redirect output and error to a log file

            if [[ $? -eq 0 ]]; then
                echo "Script ran successfully."
            else
                echo "Error running the script."
            fi
        else
            echo "Failed to send email."
        fi
    elif [[ $reader_count -lt 2 ]]; then
        EMAIL_SENT=0  # Reset flag when readers disconnect
    fi

    sleep 10  # Adjust check interval as needed
done
