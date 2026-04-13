#!/bin/bash
# Telegram API credentials
TOKEN="7605707784:AAGlNQXA0zTmu8zy09X28_1pD_3wTvgtq20"
CHAT_ID="-4727156596"
TELEGRAM_API="https://api.telegram.org/bot$TOKEN/sendMessage"

send_telegram_message() {
    local MESSAGE="$1"
    curl -s -X POST "$TELEGRAM_API" -d "chat_id=$CHAT_ID" -d "text=$MESSAGE" >/dev/null
}

# Ensure pcscd service is running
sudo systemctl start pcscd

if ! sudo systemctl is-active --quiet pcscd; then
    send_telegram_message "🚨 Error: pcscd service failed to start on STUDENT ATTENDANCE PI!"
    exit 1
fi

# Detect NFC readers
output=$(timeout 5s pcsc_scan)
reader_count=$(echo "$output" | grep -c "Reader")

# Send alerts based on the number of readers detected
if [[ $reader_count -eq 4 ]]; then
    send_telegram_message "✅ ALL NFC Readers Online From STUDENT ATTENDANCE PI"
elif [[ $reader_count -eq 3 ]]; then
    send_telegram_message "⚠️ 3 nfc online check 1 reader From STUDENT ATTENDANCE PI"
elif [[ $reader_count -eq 2 ]]; then
    send_telegram_message "⚠️ 2 nfc online check 2 reader From STUDENT ATTENDANCE PI"
elif [[ $reader_count -eq 1 ]]; then
    send_telegram_message "⚠️ Only One NFC Reader Online From STUDENT ATTENDANCE PI"
elif [[ $reader_count -eq 0 ]]; then
    send_telegram_message "🚨 No NFC Readers Detected From STUDENT ATTENDANCE PI!"
fi
