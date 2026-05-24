# Installation Guide

This guide provides detailed instructions for installing and configuring OpenFrAIme.

## Quick Start

1. **Clone the Repository**
   ```bash
   git clone https://github.com/your-org/openfraime.git
   cd openfraime
   ```

2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the Installer**
   ```bash
   chmod +x install.sh
   ./install.sh
   ```

## Installation Details

### The `install.sh` Script
The installer manages the global registry located at `~/.openfraime_registry.json`. It handles two primary installation modes:

#### 1. Single Instance (Default)
When you select "no" for multiple installations, the current directory is registered as the `default` identity. This is ideal for users who only need one AI agent instance.

#### 2. Multi-Instance (Advanced)
When you select "yes" for multiple installations, you can assign:
- **Name**: A human-readable identifier.
- **Number**: A numeric identifier for quick referencing.
- **ID**: Automatically generated from the name and number.

This allows you to have multiple isolated OpenFrAIme deployments on the same machine, each with its own knowledge base and operational state.

## Configuration

### Environment Variables
You can override the installation root using the `OPENFRAIME_HOME` environment variable:
```bash
export OPENFRAIME_HOME=/path/to/your/instance
```

### Registry Management
The registry tracks all installations. You can check the status of your registered instances using the CLI:
```bash
openfraime status
```

## Troubleshooting

- **Path Issues**: If the dispatcher cannot find the root, ensure you have run `./install.sh` or set `OPENFRAIME_HOME`.
- **Permission Errors**: Ensure the `install.sh` script and binary scripts in `bin/` are executable.
