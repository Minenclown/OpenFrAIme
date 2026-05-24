
import os
import sys
import json
from pathlib import Path

def resolve_root(identity=None):
    # 1. Explicit Identity lookup in Registry
    registry_path = os.path.expanduser("~/.openfraime_registry.json")
    
    if identity:
        if os.path.exists(registry_path):
            try:
                with open(registry_path, 'r') as f:
                    data = json.load(f)
                    for inst in data.get('instances', []):
                        if inst['id'] == identity or inst['name'] == identity or str(inst['number']) == identity:
                            return inst['path']
            except Exception:
                pass
        print(f"Error: Identity '{identity}' not found in registry.", file=sys.stderr)
        sys.exit(1)

    # 2. Environment Variable override
    env_home = os.environ.get("OPENFRAIME_HOME")
    if env_home:
        return env_home

    # 3. Self-Discovery (The "Standalone" Magic)
    # Calculate root based on this file's location: /bin/openfraime-dispatcher.py -> /
    try:
        current_file = Path(__file__).resolve()
        if 'bin' in current_file.parts:
            # Return the parent of 'bin'
            return str(current_file.parents[1])
    except Exception:
        pass

    # 4. Registry Default Fallback
    if os.path.exists(registry_path):
        try:
            with open(registry_path, 'r') as f:
                data = json.load(f)
                default_id = data.get('default_id')
                if default_id:
                    for inst in data.get('instances', []):
                        if inst['id'] == default_id:
                            return inst['path']
        except Exception:
            pass

    print("Error: Could not resolve OpenFrAIme root path. Please run ./install.sh", file=sys.stderr)
    sys.exit(1)

# --- Rest of the Dispatcher Logic ---
import argparse

def main():
    parser = argparse.ArgumentParser(description="OpenFrAIme CLI Dispatcher")
    parser.add_argument("command", help="Command to execute")
    parser.add_argument("identity", nargs="?", default=None, help="Target instance identity")
    parser.add_argument("args", nargs=argparse.REMAINDER, help="Arguments for the command")
    
    args = parser.parse_args()
    
    # RESOLVE ROOT using the Discovery Chain
    root_path = resolve_root(args.identity)
    
    # Set environment for children
    os.environ["OPENFRAIME_HOME"] = root_path
    
    # Locate the script
    script_path = os.path.join(root_path, "lib", "cli", f"{args.command}.py")
    
    if not os.path.exists(script_path):
        print(f"Error: Command script not found at {script_path}", file=sys.stderr)
        sys.exit(1)
        
    # Execute script
    import subprocess
    cmd = [sys.executable, script_path] + args.args
    # If identity was provided, we might want to pass it to the script too
    if args.identity:
        cmd.insert(1, args.identity)
        
    result = subprocess.run(cmd, capture_output=False)
    sys.exit(result.returncode)

if __name__ == "__main__":
    main()
