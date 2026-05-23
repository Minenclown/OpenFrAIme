# OpenFrAIme Installer & Registry System Design

## 1. Overview
The Installation and Identity layer transitions OpenFrAIme from a "path-guessing" model to a formal "Registration" model. This ensures that multiple instances of OpenFrAIme can coexist on a single machine and be managed via a central CLI dispatcher.

## 2. The Global Registry (`~/.openfraime_registry.json`)
The registry is a JSON file located in the user's home directory that maps unique instance identifiers to their absolute filesystem paths.

### Schema
```json
{
  "version": "1.0",
  "instances": {
    "instance_id": "absolute_path",
    "office_customer_service:1": "/home/lumen/openfraime/customer_service_1",
    "research_lab:1": "/home/lumen/projects/research_1"
  },
  "primary_instance": "office_customer_service:1"
}
```
- **`instance_id`**: A unique string combining a name and a number (e.g., `name:number`).
- **`absolute_path`**: The full path to the installation root.
- **`primary_instance`**: The default ID used when no ID is specified in a CLI command.

## 3. The Installer (`install.sh`)
The installer is the standalone entry point for creating a new OpenFrAIme instance.

### Logic Flow
1. **Root Resolution**: Determine the current working directory (`CWD`) as the intended installation root.
2. **Onboarding Wizard**:
   - Prompt user for an **Instance Name** (e.g., "research").
   - Prompt user for an **Instance Number** (default: 1).
   - Validate that the resulting `instance_id` (`name:number`) does not already exist in the registry.
3. **Identity Sync**: 
   - Create/Update the `KBConfig` within the instance directory to match the assigned identity.
4. **Registry Update**:
   - Load `~/.openfraime_registry.json`.
   - Add the new `instance_id` -> `CWD` mapping.
   - Set as `primary_instance` if it's the first installation.
   - Save the registry back to disk.
5. **Environment Setup**: (Optional) Add `openfraime` CLI to the path if not already present.

## 4. The CLI Dispatcher (`openfraime` command)
The `openfraime` command acts as a proxy that resolves the target instance before executing a command.

### Command Structure
`openfraime [command] [instance_id?]`

### Dispatch Logic
1. **ID Resolution**:
   - If `instance_id` is provided: Look up the path in `~/.openfraime_registry.json`. If not found, exit with error.
   - If `instance_id` is omitted: Use the `primary_instance` from the registry.
2. **Context Execution**:
   - Determine the absolute path of the target instance.
   - Switch the working directory to that path (or pass it as a variable to the underlying tool).
   - Execute the requested `[command]` within that specific instance context.

### Example
`openfraime update research 1`
$\rightarrow$ Lookup `research:1` $\rightarrow$ `/home/lumen/projects/research_1` $\rightarrow$ `cd /home/lumen/projects/research_1 && ./bin/update`

## 5. Integration with KBConfig
To maintain consistency, the `KBConfig` (Knowledge Base Configuration) inside each instance must store:
- `instance_id`: The registered ID.
- `installation_path`: The absolute path.

The installer ensures these are written during onboarding. The CLI dispatcher can verify these values against the registry for integrity checks.

## 6. Command Flow Chart
`Shell` $\rightarrow$ `openfraime [cmd] [id]` $\rightarrow$ `Registry Lookup (~/.openfraime_registry.json)` $\rightarrow$ `Path Resolution` $\rightarrow$ `Instance Root` $\rightarrow$ `Command Execution`
