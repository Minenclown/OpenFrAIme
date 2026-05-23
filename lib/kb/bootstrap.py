#!/usr/bin/env python3
"""
StateBootstrap - Auto-provisioning logic for OpenFraime state files.
Scan project for .template.json files and ensure they exist in the local instance.
"""
import os
import shutil
from pathlib import Path

def provision_state_files(project_root: Path, instance_root: Path):
    """
    Scans for .template.json files in project_root and copies them to 
    instance_root as .json files if they are missing.
    """
    print(f"[*] Bootstrapping state from {project_root} to {instance_root}...")
    
    templates = list(project_root.glob("**/*.template.json"))
    provisioned_count = 0
    
    for template_path in templates:
        # Extract relative path and target filename (remove .template.json -> .json)
        rel_path = template_path.relative_to(project_root)
        # Example: agents/main/agent/models.json.template.json -> agents/main/agent/models.json
        target_filename = template_path.name.replace(".template.json", ".json")
        target_path = instance_root / rel_path.parent / target_filename
        
        if not target_path.exists():
            print(f"    [+] Missing: {target_path.relative_to(instance_root)} -> Copying template")
            target_path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(template_path, target_path)
            provisioned_count += 1
            
    if provisioned_count > 0:
        print(f"[!] Successfully provisioned {provisioned_count} state files.")
    else:
        print("[.] All state files are present. No bootstrapping required.")

if __name__ == "__main__":
    # For standalone testing
    try:
        from .paths import get_root
        prj = get_root()
    except ImportError:
        # Fallback for direct script run
        prj = Path("/home/lumen/projects/openfraime")
    
    inst = Path.home() / ".openfraime"
    provision_state_files(prj, inst)
