#!/bin/bash
# OpenFrAIme Installer - Handles Multi-Instance Registration

REGISTRY_FILE="$HOME/.openfraime_registry.json"
INSTALL_ROOT=$(pwd)

echo "--------------------------------------------------"
echo "Welcome to the OpenFrAIme Installer"
echo "Installation Root: $INSTALL_ROOT"
echo "--------------------------------------------------"

# 1. Initialize Registry if missing
if [ ! -f "$REGISTRY_FILE" ]; then
    echo "Initializing global registry..."
    echo '{"instances": [], "default_id": null}' > "$REGISTRY_FILE"
fi

register_instance() {
    local name="$1"
    local number="$2"
    local id="$3"
    local root="$4"
    local is_default="$5"

    # Create a temporary file for atomic write
    local tmp_file=$(mktemp)
    
    # Use python for safe JSON manipulation
    python3 -c "
import json, os
reg_path = '$REGISTRY_FILE'
tmp_path = '$tmp_file'
with open(reg_path, 'r') as f:
    data = json.load(f)

# Remove any existing instance with same id, name or number to avoid duplicates
data['instances'] = [i for i in data['instances'] if i['id'] != '$id' and i['name'] != '$name' and i['number'] != '$number']

# Add new instance
is_default_bool = '$is_default' == 'true'
new_inst = {
    'id': '$id',
    'name': '$name',
    'number': '$number',
    'path': '$root',
    'is_default': is_default_bool
}
data['instances'].append(new_inst)

if is_default_bool:
    data['default_id'] = '$id'

with open(tmp_path, 'w') as f:
    json.dump(data, f, indent=2)
"
    mv "$tmp_file" "$REGISTRY_FILE"
}

# Onboarding Workflow
read -p "Are multiple installations planned? (y/n): " MULTI_PLAN
if [[ "$MULTI_PLAN" != "y" ]]; then
    echo "Registering as 'default' instance..."
    register_instance "Default Instance" "0" "default" "$INSTALL_ROOT" "true"
    echo "Installation complete. Set as default."
else
    while true; do
        echo "Please provide a Name and/or Number for this instance:"
        read -p "Name: " INST_NAME
        read -p "Number: " INST_NUM

        if [[ -z "$INST_NAME" && -z "$INST_NUM" ]]; then
            read -p "You indicated multiple systems but gave no identity. Revise this or try naming again? (y/n): " CORRECT
            if [[ "$CORRECT" == "y" ]]; then
                continue
            else
                echo "Falling back to 'default'..."
                register_instance "Default Instance" "0" "default" "$INSTALL_ROOT" "true"
                break
            fi
        fi

        # Generate unique ID
        INST_ID=$(echo "${INST_NAME:-instance}_${INST_NUM:-0}" | tr ' ' '_' | tr '[:upper:]' '[:lower:]')
        
        # Check uniqueness via python
        UNIQUE=$(python3 -c "
import json
with open('$REGISTRY_FILE', 'r') as f:
    data = json.load(f)
for i in data['instances']:
    if i['name'] == '$INST_NAME' or i['number'] == '$INST_NUM' or i['id'] == '$INST_ID':
        print('false')
        exit()
print('true')
")

        if [[ "$UNIQUE" == "true" ]]; then
            register_instance "$INST_NAME" "$INST_NUM" "$INST_ID" "$INSTALL_ROOT" "false"
            echo "Registered instance as '$INST_ID'."
            break
        else
            echo "Error: Identity '$INST_NAME' or number '$INST_NUM' is already taken. Try again."
        fi
    done
fi

echo "--------------------------------------------------"
echo "Setup finished successfully."
echo "--------------------------------------------------"
