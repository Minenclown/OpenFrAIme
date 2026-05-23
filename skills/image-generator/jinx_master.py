#!/usr/bin/env python3
"""
jinx_master.py - Mein Bildgenerierungs-Interface
==================================================
Lumen sagt: "generier mir Jinx" → läuft → Bild kommt in Telegram

Usage:
  python3 jinx_master.py "prompt hier"              # generieren + schicken
  python3 jinx_master.py status                      # queue status  
  python3 jinx_master.py list                       # alle bilder zeigen
  python3 jinx_master.py send <file>                # specific file schicken
"""

import os
import sys
import json
import time
import subprocess
from pathlib import Path

# Config
OUTPUT_DIR = "${OPENFRAIME_DATA_HOME}/workspace/jinx_output"
QUEUE_FILE = "/tmp/jinx_queue.txt"
WORKER_LOG = "/tmp/jinx_worker.log"
TOKEN_FILE = "${OPENFRAIME_DATA_HOME}/openfraime.json"
CHAT_ID = "6260860657"  # Lumen

def get_bot_token():
    with open(TOKEN_FILE) as f:
        data = f.read()
    import re
    match = re.search(r'"botToken": "([^"]+)"', data)
    return match.group(1) if match else None

def add_to_queue(prompt):
    """Prompt zur Queue hinzufügen"""
    with open(QUEUE_FILE, "a") as f:
        f.write(prompt + "\n")
    print(f"✅ Added to queue: {prompt}")

def get_queue():
    """Aktuelle Queue lesen"""
    if not os.path.exists(QUEUE_FILE):
        return []
    with open(QUEUE_FILE) as f:
        lines = [l.strip() for l in f.readlines() if l.strip()]
    return lines

def get_worker_status():
    """Status des Workers"""
    if os.path.exists(WORKER_LOG):
        with open(WORKER_LOG) as f:
            log = f.read()
        if "Generating:" in log:
            # Letzte Generation finden
            lines = log.split("\n")
            for line in reversed(lines):
                if "Generating:" in line:
                    return line.strip()
            for line in reversed(lines):
                if "%" in line and "|" in line:
                    return line.strip()
    return "Worker scheint zu laufen"

def send_photo(filepath, caption=""):
    """Bild zu Telegram schicken"""
    token = get_bot_token()
    if not token:
        print("❌ No bot token found")
        return False
    
    cmd = [
        "curl", "-s", "-X", "POST",
        f"https://api.telegram.org/bot{token}/sendPhoto",
        "-F", f"chat_id={CHAT_ID}",
        "-F", f"photo=@{filepath}"
    ]
    if caption:
        cmd.extend(["-F", f"caption={caption}"])
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    try:
        resp = json.loads(result.stdout)
        if resp.get("ok"):
            print(f"✅ Sent to Telegram: {filepath}")
            return True
    except:
        pass
    print(f"❌ Failed to send: {result.stdout[:200]}")
    return False

def list_images():
    """Alle generierten Bilder auflisten"""
    images = sorted(Path(OUTPUT_DIR).glob("*.png"), key=os.path.getmtime, reverse=True)
    if not images:
        print("Noch keine Bilder generiert.")
        return
    print(f"\n📸 {len(images)} Bilder in {OUTPUT_DIR}:\n")
    for i, img in enumerate(images[:10], 1):
        age = time.time() - os.path.getmtime(img)
        mins = int(age // 60)
        print(f"  {i}. {img.name} ({mins} min alt)")
    print()

def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return
    
    cmd = sys.argv[1]
    
    if cmd == "status":
        print("\n🔄 Worker Status:")
        print(get_worker_status())
        queue = get_queue()
        print(f"\n📋 Queue ({len(queue)} items):")
        for i, q in enumerate(queue, 1):
            print(f"  {i}. {q}")
        print()
        
    elif cmd == "list":
        list_images()
        
    elif cmd == "send":
        if len(sys.argv) < 3:
            # Neuestes Bild schicken
            images = sorted(Path(OUTPUT_DIR).glob("*.png"), key=os.path.getmtime, reverse=True)
            if images:
                send_photo(str(images[0]), "Jinx 🐰")
        else:
            send_photo(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "")
            
    elif cmd == "sendlatest":
        images = sorted(Path(OUTPUT_DIR).glob("*.png"), key=os.path.getmtime, reverse=True)
        if images:
            send_photo(str(images[0]), "Jinx 🐰✨")
        else:
            print("Keine Bilder gefunden.")
    
    else:
        # Annahme: es ist ein Prompt
        prompt = cmd if len(sys.argv) == 2 else " ".join(sys.argv[1:])
        add_to_queue(prompt)
        print("Bild wird generiert... Ich sag Bescheid wenn's fertig ist!")

if __name__ == "__main__":
    main()
