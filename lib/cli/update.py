#!/usr/bin/env python3
"""
Update Tool for OpenFraime.

Handles syncing the active installation with Git or a local development root.
"""

import os
import shutil
import subprocess
from pathlib import Path
from typing import Optional
from lib.kb.paths import get_root

def sync_dev(dev_root: Optional[str] = None):
    """
    Syncs the current installation with a local development root.
    
    Args:
        dev_root: Path to the dev project. Defaults to configured DEV_ROOT if available.
    """
    current_root = get_root()
    
    if dev_root is None:
        dev_root = os.getenv("OPENFRAIME_DEV_ROOT")
        if not dev_root:
            print("Error: No dev root provided and OPENFRAIME_DEV_ROOT not set.")
            return
    
    dev_path = Path(dev_root).resolve()
    if not dev_path.exists():
        print(f"Error: Dev root {dev_path} does not exist.")
        return

    print(f"Syncing {current_root} <--- {dev_path}")
    
    # We use rsync if available, otherwise a manual copy
    # Exclude .git, .env, and local state directories
    exclude_list = [
        ".git",
        ".env",
        "library/",  # Don't overwrite the actual KB data
        "backup/",
        "ghost_cache.json"
    ]
    
    try:
        # Check for rsync
        subprocess.run(["rsync", "-av", "--delete"] + 
                     [f"--exclude={x}" for x in exclude_list] + 
                     [f"{dev_path}/", f"{current_root}/"], check=True)
        print("Sync complete.")
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("Rsync not found. Falling back to manual copy...")
        # Manual copy for essential files
        for item in dev_path.rglob('*'):
            # Skip the items in exclude_list
            relative = item.relative_to(dev_path)
            if any(str(relative).startswith(ex) for ex in exclude_list):
                continue
                
            target = current_root / relative
            if item.is_dir():
                target.mkdir(parents=True, exist_ok=True)
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(item, target)
        print("Manual sync complete.")

def update_stable():
    """
    Pulls the latest stable release from GitHub.
    """
    current_root = get_root()
    print(f"Updating installation at {current_root} from stable repo...")
    
    # Simple git pull implementation
    try:
        subprocess.run(["git", "-C", str(current_root), "pull", "origin", "main"], check=True)
        print("Stable update complete.")
    except subprocess.CalledProcessError as e:
        print(f"Error updating from git: {e}")

def main():
    import sys
    if len(sys.argv) < 2:
        print("Usage: openfraime update [stable|dev [PATH]]")
        return

    cmd = sys.argv[1]
    if cmd == "update":
        sub = sys.argv[2] if len(sys.argv) > 2 else "stable"
        if sub == "dev":
            path = sys.argv[3] if len(sys.argv) > 3 else None
            sync_dev(path)
        else:
            update_stable()
    elif cmd == "dev": # support 'openfraime dev' shorthand
        path = sys.argv[2] if len(sys.argv) > 2 else None
        sync_dev(path)
    else:
        print(f"Unknown command: {cmd}")

if __name__ == "__main__":
    main()
