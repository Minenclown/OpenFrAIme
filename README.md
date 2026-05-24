# OpenFrAIme

OpenFrAIme is a high-performance, identity-aware AI framework designed for scalable knowledge management and autonomous agent operations. It enables the deployment of multiple independent "identities" (instances), each with its own isolated knowledge base and configuration, managed through a centralized global registry.

## 🏗 Architecture Overview

OpenFrAIme implements a **Standalone Deployment Model**, ensuring that each instance is physically and logically decoupled from the source code.

### Core Pillars
- **Self-Aware Discovery**: The framework utilizes a dynamic discovery chain to resolve paths, ensuring it functions regardless of its location on the disk.
- **Global Registry**: A central JSON-based registry (`~/.openfraime_registry.json`) tracks all installed identities and their operational paths.
- **KBConfig Core**: The technical heart that ensures identity-aware path resolution and serves as the single source of truth for every instance's environment.
- **CLI Dispatcher**: A centralized entry point that routes commands to the correct instance based on identity, environment variables, or self-location.

## 🚀 Quick Start

### Installation
Deploy a standalone instance by running the installation script from the project root:
```bash
./install.sh
```
During installation, you can choose between a **Single Instance** (registers as `default`) or **Multi-Instance** mode (assigns a unique Name and Number).

### Basic Usage
The CLI is identity-aware. You can target specific instances or use the default:

- **Status check (Default)**: `openfraime status`
- **Targeting a specific instance**: `openfraime status my-bot-1`

## 🛠 Technical Specifications

- **Language**: Python 3.10+
- **Dependencies**: `chromadb`, `pypdf`, `sentence-transformers` (see `requirements.txt`)
- **Persistence**: Local SQLite and Vector DBs (ChromaDB) per instance.

---
*Detailed technical guides and auditing reports are available in the accompanying documentation repository.*
