#!/bin/bash
# send_jinx.sh - Send latest Jinx image to Telegram
# Usage: ./send_jinx.sh [chat_id]

# Extract bot token from openfraime.json
BOT_TOKEN=$(cat ~/.openfraime/openfraime.json | grep -o '"botToken": "[^"]*"' | cut -d'"' -f4)

if [ -z "$BOT_TOKEN" ]; then
    echo "Error: No bot token found"
    exit 1
fi

CHAT_ID="${1:-6260860657}"  # Default: Lumen
IMAGE=$(ls -t ${OPENFRAIME_DATA_HOME}/workspace/jinx_output/*.png 2>/dev/null | head -1)

if [ -z "$IMAGE" ]; then
    echo "Error: No image found in jinx_output/"
    exit 1
fi

echo "Sending $IMAGE to chat $CHAT_ID..."

curl -s -X POST "https://api.telegram.org/bot$BOT_TOKEN/sendPhoto" \
    -F "chat_id=$CHAT_ID" \
    -F "photo=@$IMAGE" \
    -F "caption=Jinx 🐰✨"

echo ""
echo "Done!"
