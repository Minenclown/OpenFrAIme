"""Configuration paths for Treechat CLI."""

import os
from pathlib import Path

# Base config directory
CONFIG_DIR = Path.home() / ".config" / "treechat"
CREDENTIALS_FILE = CONFIG_DIR / "credentials.toml"

# Default Space ID (hardcoded fallback - can be overridden via env var)
DEFAULT_SPACE_ID = "936c7f2f-6831-4947-a550-dc6ebe1cdeee"


def ensure_config_dir():
    """Ensure config directory exists with correct permissions."""
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    # Set permissions to 700 (rwx------)
    os.chmod(CONFIG_DIR, 0o700)


def get_credentials_path() -> Path:
    """Get the credentials file path."""
    return CREDENTIALS_FILE


def get_space_id() -> str:
    """Get the Space ID.
    
    Priority:
    1. TREECHAT_SPACE_ID environment variable
    2. DEFAULT_SPACE_ID constant (fallback)
    
    Returns:
        The configured Space ID string.
    """
    return os.environ.get("TREECHAT_SPACE_ID", DEFAULT_SPACE_ID)
