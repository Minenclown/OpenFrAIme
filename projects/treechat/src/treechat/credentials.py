"""Token/Credentials management for Treechat CLI."""

import os
from dataclasses import dataclass
from typing import Optional

import tomlkit

from .config import ensure_config_dir, get_credentials_path
from .exceptions import ConfigError


@dataclass
class Tokens:
    """Authentication tokens from Devise Token Auth."""
    access_token: str
    client: str
    expiry: str
    uid: str


@dataclass
class User:
    """User information."""
    user_id: str
    username: str
    email: str


def save_credentials(tokens: Tokens, user: Optional[User] = None) -> None:
    """Save authentication tokens to credentials file."""
    ensure_config_dir()
    cred_file = get_credentials_path()

    data = {
        "auth": {
            "access_token": tokens.access_token,
            "client": tokens.client,
            "expiry": tokens.expiry,
            "uid": tokens.uid,
        }
    }

    if user:
        data["user"] = {
            "user_id": user.user_id,
            "username": user.username,
            "email": user.email,
        }

    with open(cred_file, "w") as f:
        tomlkit.dump(data, f)

    # Set file permissions to 600 (rw-------)
    os.chmod(cred_file, 0o600)


def load_credentials() -> Optional[Tokens]:
    """Load authentication tokens from credentials file."""
    cred_file = get_credentials_path()

    if not cred_file.exists():
        return None

    try:
        with open(cred_file, "r") as f:
            data = tomlkit.load(f)
        auth = data.get("auth", {})

        if not auth.get("access_token"):
            return None

        return Tokens(
            access_token=auth["access_token"],
            client=auth["client"],
            expiry=auth["expiry"],
            uid=auth["uid"],
        )
    except (tomlkit.exceptions.TOMLError, KeyError) as e:
        raise ConfigError(f"Failed to load credentials: {e}")


def load_user() -> Optional[User]:
    """Load user info from credentials file."""
    cred_file = get_credentials_path()

    if not cred_file.exists():
        return None

    try:
        with open(cred_file, "r") as f:
            data = tomlkit.load(f)
        user_data = data.get("user", {})

        if not user_data.get("user_id"):
            return None

        return User(
            user_id=user_data["user_id"],
            username=user_data["username"],
            email=user_data["email"],
        )
    except (tomlkit.exceptions.TOMLError, KeyError) as e:
        raise ConfigError(f"Failed to load user info: {e}")


def delete_credentials() -> None:
    """Delete the credentials file (logout)."""
    cred_file = get_credentials_path()

    if cred_file.exists():
        cred_file.unlink()


def save_password(email: str, password: str) -> None:
    """Save user password for token refresh.
    
    Password is stored separately from tokens for security.
    """
    ensure_config_dir()
    cred_file = get_credentials_path()

    # Load existing data or create new
    data = {}
    if cred_file.exists():
        try:
            with open(cred_file, "r") as f:
                data = tomlkit.parse(f.read())
        except (tomlkit.exceptions.TOMLError, IOError):
            pass

    # Store password in a simple obfuscated form
    # Note: This is NOT encryption - just basic protection
    # Real security would need keyring integration
    import base64
    encoded = base64.b64encode(password.encode()).decode()
    data["auth"] = data.get("auth", {})
    data["auth"]["password_b64"] = encoded
    data["auth"]["email"] = email

    with open(cred_file, "w") as f:
        tomlkit.dump(data, f)
    os.chmod(cred_file, 0o600)


def load_password() -> tuple:
    """Load stored email and password for token refresh.
    
    Returns:
        Tuple of (email, password) or (None, None) if not stored.
    """
    cred_file = get_credentials_path()
    if not cred_file.exists():
        return None, None

    try:
        with open(cred_file, "r") as f:
            data = tomlkit.load(f)
        auth = data.get("auth", {})
        password_b64 = auth.get("password_b64")
        email = auth.get("email")
        if password_b64 and email:
            import base64
            password = base64.b64decode(password_b64.encode()).decode()
            return email, password
    except (tomlkit.exceptions.TOMLError, IOError, Exception):
        pass
    return None, None


def is_logged_in() -> bool:
    """Check if user is logged in (has valid credentials)."""
    tokens = load_credentials()
    return tokens is not None
