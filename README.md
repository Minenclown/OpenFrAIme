# OpenFrAIme

OpenFrAIme is a multi-instance, identity-aware AI framework designed for scalable knowledge management and autonomous agent operations. It enables the deployment of multiple independent "identities" (instances), each with its own isolated knowledge base and configuration, all managed through a centralized global registry.

## 🏗 Architecture Overview

OpenFrAIme utilizes a **Split-Repo Model** to separate operational code from documentation and auditing:
- **Code Repository** (`/projects/openfraime/`): Contains the core logic, CLI tools, agent implementations, and installation scripts.
- **Information Repository** (`/projects/openfraime_info/`): Serves as the single source of truth for documentation, technical audits, and system guides.

### Core Components
- **Global Registry**: A JSON-based registry (`~/.openfraime_registry.json`) that tracks all installed instances, their paths, and their operational identities.
- **CLI Dispatcher**: A "Self-Aware" entry point that routes commands to the correct instance based on the provided identity or the configured default.
- **KBConfig**: The technical core that ensures identity-aware path resolution and serves as the single source of truth for every instance's environment.

## 🚀 Getting Started

### Installation
To install and register a new OpenFrAIme instance, run the installation script from the project root:
```bash
./install.sh
```
During installation, you will be asked if you plan to run multiple installations. 
- **Single Instance**: Registers the current path as the `default` identity.
- **Multi-Instance**: Allows you to assign a unique **Name** and **Number** to the instance, generating a unique instance ID.

### Basic Usage
The CLI follows an identity-aware command structure:
```bash
openfraime [command] [identity?] [args...]
```

- **Using the Default Instance**:
  ```bash
  openfraime status
  ```
- **Targeting a Specific Instance**:
  ```bash
  openfraime status my-identity-1
  ```
  *(You can use the instance ID, name, or number from the registry).*

## 🛠 Technical Core: KBConfig
The `KBConfig` singleton is responsible for resolving all paths relative to the active identity. It ensures that the system remains "identity-aware" by dynamically adjusting the `OPENFRAIME_HOME` environment variable.

- **Base Path**: Resolved via the global registry or `KB_BASE_PATH`.
- **Library**: Manages the `biblio.db` and vector databases (ChromaDB).
- **Workspace**: Isolated working directories for each identity.

## 🔐 Authentication & Pairing
Identity-aware pairing allows secure connection between the CLI and specific instances. Use the pairing command to authorize an instance:
```bash
openfraime pairing --instance [ID] approve
```

---
*For detailed technical guides, please visit the documentation repository at `/projects/openfraime_info/docs/`.*
