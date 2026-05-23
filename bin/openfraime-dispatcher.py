#!/usr/bin/env python3
import os
import sys
import json
import subprocess
from pathlib import Path
from typing import Optional

# --- RELATIVE IMPORT WORKAROUND ---
# The dispatcher is in bin/, the root is project_root/
# We need to find the root first before importing anything from lib/
def resolve_root_manually():
    # Start from the directory where the dispatcher is located
    current_path = Path(__file__).resolve().parent
    # Crawl up one level to get to the project root
    root = current_path.parent
    return root

ROOT = resolve_root_manually()
sys.path.insert(0, str(ROOT))

# Now we can import from lib/
try:
    from lib.kb.paths import get_root
    from lib.cli.registry import get_openfraime_registry
except ImportError as e:
    # Fallback for environments where project structure differs
    # but we try to be helpful
    print(f"Internal Dispatcher Error: Could not import modules from {ROOT}. {e}")
    sys.exit(1)

REGISTRY_FILE = Path.home() / ".openfraime_registry.json"

def resolve_identity(identity_str: str) -> Path:
    """Resolves an identity string (id, name, or number) to an absolute path."""
    if not REGISTRY_FILE.exists():
        print("Error: Global registry not found. Please run install.sh first.")
        sys.exit(1)

    with open(REGISTRY_FILE, 'r') as f:
        data = json.load(f)

    matches = []
    for inst in data['instances']:
        if identity_str == inst['id'] or identity_str == inst['name'] or identity_str == inst['number']:
            matches.append(inst)

    if len(matches) == 1:
        return Path(matches[0]['path']).resolve()
    elif len(matches) > 1:
        print(f"Error: Identity '{identity_str}' is ambiguous. Multiple matches found.")
        sys.exit(1)
    else:
        print(f"Error: Identity '{identity_str}' could not be uniquely resolved in the registry.")
        sys.exit(1)

def resolve_default() -> Path:
    """Resolves the default instance path."""
    if not REGISTRY_FILE.exists():
        print("Error: Global registry not found. Please run install.sh first.")
        sys.exit(1)

    with open(REGISTRY_FILE, 'r') as f:
        data = json.load(f)
    
    default_id = data.get('default_id')
    for inst in data['instances']:
        if inst['id'] == default_id:
            return Path(inst['path']).resolve()
    
    print("Error: No default instance configured. Please run install.sh.")
    sys.exit(1)

def print_help_local(registry):
    print("\nOpenFrAIme CLI Dispatcher")
    print("==========================")
    print("Usage: openfraime [command] [identity?] [args...]\n")
    print("Available Commands:")
    for cmd in registry.list_commands():
        aliases = f" ({', '.join(cmd.aliases)})" if cmd.aliases else ""
        print(f"  {cmd.name:<10}{aliases:<15} {cmd.description}")
    print("\nOptional: [identity] corresponds to an instance ID, name, or number in the registry.")

def main():
    registry = get_openfraime_registry()

    if len(sys.argv) < 2:
        print_help_local(registry)
        sys.exit(1)

    # 2. Identify Command
    cmd_name = sys.argv[1]
    cmd_def = registry.get_command(cmd_name)

    if not cmd_def:
        print(f"Error: Unknown command '{cmd_name}'.")
        print("Run 'openfraime help' for a list of available commands.")
        sys.exit(1)

    # 3. Handle Built-ins
    if cmd_def.is_builtin:
        if cmd_def.name == "help":
            print_help_local(registry)
            return

    # 4. Resolve Instance Identity
    identity = None
    args_start_idx = 2

    if len(sys.argv) > 2:
        potential_id = sys.argv[2]
        if REGISTRY_FILE.exists():
            with open(REGISTRY_FILE, 'r') as f:
                reg_data = json.load(f)
                all_ids = set()
                for inst in reg_data['instances']:
                    all_ids.update([inst['id'], inst['name'], inst['number']])
                
                if potential_id in all_ids:
                    identity = potential_id
                    args_start_idx = 3

    if identity:
        target_path = resolve_identity(identity)
    else:
        target_path = resolve_default()

    # 5. Prepare Execution
    env = os.environ.copy()
    env["OPENFRAIME_HOME"] = str(target_path)

    if cmd_def.script_path:
        script_path = target_path / "lib" / "cli" / cmd_def.script_path
    else:
        print(f"Error: Command '{cmd_name}' is registered but has no associated script path.")
        sys.exit(1)

    if not script_path.exists():
        print(f"Error: Command script not found at {script_path}")
        sys.exit(1)

    actual_args = sys.argv[args_start_idx:]

    # 6. Execute
    try:
        final_process_args = ["python3", str(script_path)] + actual_args
        subprocess.run(final_process_args, env=env)
    except Exception as e:
        print(f"Dispatcher Execution Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
