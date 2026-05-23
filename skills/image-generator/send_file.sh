#!/bin/bash
# send_file.sh - Send any file to Telegram
# Usage: ./send_file.sh <file_path> [chat_id] [caption]

# Extract bot token from openfraime.json
BOT_TOKEN=$(cat ~/.openfraime/openfraime.json | grep -o '"botToken": "[^"]*"' | cut -d'"' -f4)

if [ -z "$BOT_TOKEN" ]; then
    echo "Error: No bot token found"
    exit 1
fi

if [ -z "$1" ]; then
    echo "Usage: $0 <file_path> [chat_id] [caption]"
    exit 1
fi

FILE="$1"
CHAT_ID="${2:-6260860657}"
CAPTION="${3:-}"

if [ ! -f "$FILE" ]; then
    echo "Error: File not found: $FILE"
    exit 1
fi

# Determine file type
MIME=$(file --mime-type -b "$FILE" 2>/dev/null || echo "application/octet-stream")
EXT="${FILE##*.}"

echo "Sending $FILE (type: $MIME) to chat $CHAT_ID..."

# Check if it's an image
if [[ "$MIME" == image/* ]]; then
    # Send as photo
    if [ -z "$CAPTION" ]; then
        curl -s -X POST "https://api.telegram.org/bot$BOT_TOKEN/sendPhoto" \
            -F "chat_id=$CHAT_ID" \
            -F "photo=@$FILE"
    else
        curl -s -X POST "https://api.telegram.org/bot$BOT_TOKEN/sendPhoto" \
            -F "chat_id=$CHAT_ID" \
            -F "photo=@$FILE" \
            -F "caption=$CAPTION"
    fi
elif [[ "$MIME" == video/* ]]; then
    # Send as video
    if [ -z "$CAPTION" ]; then
        curl -s -X POST "https://api.telegram.org/bot$BOT_TOKEN/sendVideo" \
            -F "chat_id=$CHAT_ID" \
            -F "video=@$FILE"
    else
        curl -s -X POST "https://api.telegram.org/bot$BOT_TOKEN/sendVideo" \
            -F "chat_id=$CHAT_ID" \
            -F "video=@$FILE" \
            -F "caption=$CAPTION"
    fi
elif [[ "$MIME" == audio/* ]]; then
    # Send as audio
    curl -s -X POST "https://api.telegram.org/bot$BOT_TOKEN/sendAudio" \
        -F "chat_id=$CHAT_ID" \
        -F "audio=@$FILE" \
        -F "caption=$CAPTION"
elif [[ "$MIME" == application/pdf ]]; then
    # Send as document
    curl -s -X POST "https://api.telegram.org/bot$BOT_TOKEN/sendDocument" \
        -F "chat_id=$CHAT_ID" \
        -F "document=@$FILE" \
        -F "caption=$CAPTION"
else
    # Default: send as document
    curl -s -X POST "https://api.telegram.org/bot$BOT_TOKEN/sendDocument" \
        -F "chat_id=$CHAT_ID" \
        -F "document=@$FILE" \
        -F "caption=$CAPTION"
fi

echo ""
echo "Done!"
