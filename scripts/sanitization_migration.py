#!/usr/bin/env python3
import os
import json
import shutil
from pathlib import Path

PROJECT_ROOT = Path("/home/lumen/projects/openfraime")
INSTANCE_ROOT = Path.home() / ".openfraime"

# Files to migrate
STATE_FILES = [
    "agents/ideelio/.openclaw/workspace-state.json",
    "agents/ideelio/agent/auth-profiles.json",
    "agents/ideelio/agent/models.json",
    "agents/frontware/.openclaw/workspace-state.json",
    "agents/frontware/agent/auth-profiles.json",
    "agents/frontware/agent/models.json",
    "agents/sirstern/.openclaw/workspace-state.json",
    "agents/sirstern/agent/auth-profiles.json",
    "agents/sirstern/agent/models.json",
    "agents/biblio/.openclaw/workspace-state.json",
    "agents/biblio/agent/biblio_state.json",
    "agents/biblio/agent/auth-profiles.json",
    "agents/biblio/agent/models.json",
    "agents/main/agent/auth-profiles.json",
    "agents/main/agent/models.json",
    "agents/main/agent/auth-state.json",
    "agents/hypester/.openclaw/workspace-state.json",
    "agents/hypester/agent/auth-profiles.json",
    "agents/hypester/agent/models.json",
    "agents/softaware/.openclaw/workspace-state.json",
    "agents/softaware/agent/auth-profiles.json",
    "agents/softaware/agent/models.json",
    "agents/specialista/.openclaw/workspace-state.json",
    "agents/specialista/agent/auth-profiles.json",
    "agents/specialista/agent/models.json",
]

def sanitize(obj):
    if isinstance(obj, dict):
        return {k: sanitize(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [sanitize(i) for i in obj]
    return "TEMPLATE_VALUE"

def bootstrap_state():
    """Logic to be integrated into OpenFraime core."""
    print(f"Checking state synchronization from {PROJECT_ROOT} to {INSTANCE_ROOT}")
    
    # Find all .template.json files in the project root
    for template_path in PROJECT_ROOT.glob("**/*.template.json"):
        # Determine the intended local state path
        rel_path = template_path.relative_to(PROJECT_ROOT)
        json_path = rel_path.with_suffix("").with_suffix(".json") # removes .template.json, adds .json
        # Note: rel_path is e.g., 'agents/ideelio/agent/models.template.json'
        # result should be 'agents/ideelio/agent/models.json'
        
        # Fixed logic for extension replacement
        state_filename = template_path.name.replace(".template.json", ".json")
        state_rel_path = template_path.parent / state_filename
        target_path = INSTANCE_ROOT / state_rel_path
        
        if not target_path.exists():
            print(f"Provisioning missing state file: {target_path}")
            target_path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(template_path, target_path.with_suffix(".json")) # wait, the template is already .json
            # Better:
            shutil.copy(template_path, target_path)
            # Rename the copied file from .template.json to .json
            target_path.rename(target_path.with_name(state_filename))

def main():
    # 1. Migrate State
    for rel_path in STATE_FILES:
        src = PROJECT_ROOT / rel_path
        dst = INSTANCE_ROOT / rel_path
        
        if src.exists():
            print(f"Migrating {rel_path} -> {dst}")
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(src, dst)
            
            # 2. Create Template
            template_path = src.with_suffix(".template.json")
            with open(src, 'r') as f:
                data = json.load(f)
            
            with open(template_path, 'w') as f:
                json.dump(sanitize(data), f, indent=2)
            
            # Remove original
            src.unlink()
        else:
            print(f"Skipping {rel_path} - not found in project root")

    # To allow testing the bootstrap, we keep the function here.
    # In a real implementation, this would be in lib/core/bootstrap.py
    # bootstrap_state()

if __name__ == "__main__":
    main()
