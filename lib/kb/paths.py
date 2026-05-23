#!/usr/bin/env python3
"""
paths.py - Centralized Path Resolution Utility for OpenFraime

This module implements the 'Self-Aware' discovery chain to determine the 
OpenFraime root directory across different execution environments.

Discovery Priority:
1. OPENFRAIME_HOME environment variable.
2. Script-relative discovery (scanning upwards for root markers).
3. Sane default (~/.openfraime).
"""

import os
from pathlib import Path
from typing import Optional

# Marker files that indicate a directory is the project root
ROOT_MARKERS = {
    "config.example.json",
    ".env.example",
    "lib/kb/config.py",
}

def resolve_openfraime_root() -> Path:
    """
    Resolves the root directory of the OpenFraime installation.
    
    Returns:
        Path: The absolute path to the OpenFraime root.
    """
    # 1. Explicit Override via Environment Variable
    env_home = os.getenv("OPENFRAIME_HOME")
    if env_home:
        return Path(env_home).resolve()

    # 2. Script-Relative Discovery
    # We start from the current file's location and crawl upwards
    current_path = Path(__file__).resolve()
    
    # Crawl up to the system root
    for parent in [current_path] + list(current_path.parents):
        # Check for any of the root markers relative to this parent
        for marker in ROOT_MARKERS:
            if (parent / marker).exists():
                return parent

    # 3. Fallback to Default Path
    default_home = Path.home() / ".openfraime"
    if default_home.exists():
        return default_home
        
    fallback_project = Path.home() / "projects" / "openfraime"
    if fallback_project.exists():
        return fallback_project

    # Ultimate fallback
    return default_home

# Global cache for the resolved root to avoid repeated disk scans
_RESOLVED_ROOT: Optional[Path] = None

def get_root() -> Path:
    """Cached access to the resolved OpenFraime root."""
    global _RESOLVED_ROOT
    if _RESOLVED_ROOT is None:
        _RESOLVED_ROOT = resolve_openfraime_root()
    return _RESOLVED_ROOT
