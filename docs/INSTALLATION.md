# OpenFrAIme Installation & Deployment Guide

## 📦 The Deployment Model

OpenFrAIme differs from standard AI wrappers by using a **Physical Deployment Model**. Instead of merely registering a path to a source folder, `install.sh` creates a full, standalone copy of the framework's core logic in your home directory (typically `~/.openfraime` or `~/.openfraime_[id]`).

### Why this matters:
- **Absolute Independence**: Your active instance does not depend on the source repository. You can delete, move, or update the repo folder without affecting your live agents.
- **Zero-Config Portability**: The system is designed to be "Smarter than a Path". If the registry is lost, the framework can still find itself.

## 🚀 Installation Steps

### 1. Clone and Enter
```bash
git clone https://github.com/Minenclown/OpenFrAIme.git
cd OpenFrAIme
```

### 2. Run the Deployment Script
```bash
chmod +x install.sh
./install.sh
```

### 3. Configuration Choices
- **Single Instance**: The fastest way to get started. Creates `~/.openfraime` and sets it as the `default` identity.
- **Multi-Instance**: Allows you to deploy multiple agents with isolated knowledge. You will be asked for a **Name** and **Number** (e.g., "Research-Agent", "1"). This creates a unique directory like `~/.openfraime_research_1`.

## 🔍 The Discovery Chain (How it works)

To prevent system failure when configuration files are moved or deleted, OpenFrAIme uses a priority-based discovery chain to locate its root path:

1. **Explicit Identity** $ightarrow$ If you provide a name/number, it looks up the path in the Global Registry.
2. **Environment Variable** $ightarrow$ If `OPENFRAIME_HOME` is set, it takes absolute precedence.
3. **Self-Discovery** $ightarrow$ The dispatcher calculates its own absolute position on the disk and resolves the root relative to its location.
4. **Registry Default** $ightarrow$ If no other method works, it falls back to the `default` entry in the registry.

## 🛠 Troubleshooting

**"Command not found" or "Python error"**
Ensure you have the required dependencies installed:
```bash
pip install -r requirements.txt
```

**Resetting an Instance**
To completely reset a specific identity, remove its folder in the home directory and the corresponding entry in `~/.openfraime_registry.json`.
