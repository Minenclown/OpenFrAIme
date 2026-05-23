"""Authentication logic for Treechat CLI."""

import time
from typing import Optional

import httpx

from .client import TreechatClient, BASE_URL
from .credentials import Tokens, User, save_credentials, save_password, load_credentials, load_password, load_user, delete_credentials
from .exceptions import AuthError


# Auth endpoints are at ROOT (not /api/v1/) - Devise Token Auth requires this
# Login endpoint: /auth/sign_in (at root)
# API endpoints: /api/v1/* (see api.py BASE_URL)
AUTH_BASE_URL = "https://knov-prod.onrender.com"


def is_token_expired(tokens: Tokens) -> bool:
    """Check if a token is expired or about to expire.
    
    Args:
        tokens: The tokens to check.
        
    Returns:
        True if expired or will expire within 60 seconds.
    """
    if not tokens or not tokens.expiry:
        return False
    try:
        expiry_ts = int(tokens.expiry)
        # Add 60 second buffer for clock skew
        return time.time() > (expiry_ts - 60)
    except (ValueError, TypeError):
        return False


def login(email: str, password: str) -> User:
    """Authenticate user and save tokens.

    Args:
        email: User's email address.
        password: User's password.

    Returns:
        User object with user information.

    Raises:
        AuthError: If login fails.
    """
    # POST to sign_in endpoint - extract tokens from headers
    # NOTE: Auth endpoint is at root (/auth/sign_in), not /api/v1/auth/sign_in
    resp = httpx.post(
        f"{AUTH_BASE_URL}/auth/sign_in",
        json={"email": email, "password": password}
    )

    if not resp.is_success:
        raise AuthError(f"Login failed: Invalid credentials")

    # Extract tokens from response headers (Devise Token Auth pattern)
    access_token = resp.headers.get("access-token")
    client_id = resp.headers.get("client")
    expiry = resp.headers.get("expiry")
    uid = resp.headers.get("uid")

    if not all([access_token, client_id, expiry, uid]):
        raise AuthError("Login failed: Invalid credentials - missing token headers")

    # Extract user data from response body
    data = resp.json()
    user_data = data.get("data", {})

    tokens = Tokens(
        access_token=access_token,
        client=client_id,
        expiry=expiry,
        uid=uid,
    )

    user = User(
        user_id=str(user_data.get("id", "")),
        username=user_data.get("name", email.split("@")[0]),
        email=email,
    )

    # Save credentials
    save_credentials(tokens, user)
    save_password(email, password)  # Save for token refresh

    return user


def refresh_token() -> bool:
    """Refresh the authentication token using stored credentials.
    
    This uses the /auth/sign_in endpoint with stored email/password
    to obtain new tokens when the current ones expire.
    
    Returns:
        True if refresh successful, False otherwise.
    """
    email, password = load_password()
    
    if not email or not password:
        return False
    
    try:
        # Use httpx directly to bypass TreechatClient (which needs valid tokens)
        resp = httpx.post(
            f"{AUTH_BASE_URL}/auth/sign_in",
            json={"email": email, "password": password}
        )
        
        if not resp.is_success:
            return False
        
        # Extract new tokens from response headers
        access_token = resp.headers.get("access-token")
        client_id = resp.headers.get("client")
        expiry = resp.headers.get("expiry")
        uid = resp.headers.get("uid")
        
        if not all([access_token, client_id, expiry, uid]):
            return False
        
        # Load existing credentials and update tokens
        tokens = load_credentials()
        user = load_user()
        
        if tokens:
            tokens.access_token = access_token
            tokens.client = client_id
            tokens.expiry = expiry
            tokens.uid = uid
            save_credentials(tokens, user)
        else:
            # Create new tokens and save
            new_tokens = Tokens(
                access_token=access_token,
                client=client_id,
                expiry=expiry,
                uid=uid,
            )
            save_credentials(new_tokens, user)
        
        return True
        
    except Exception:
        return False


def logout() -> None:
    """Logout user and delete stored credentials.

    Attempts to notify the server, but always deletes local credentials.
    """
    tokens = load_credentials()

    if tokens:
        try:
            client = TreechatClient(tokens)
            client.delete("/auth/sign_out")
            client.close()
        except Exception:
            # Ignore server errors, we still want to delete local credentials
            pass

    delete_credentials()


def get_current_user() -> Optional[User]:
    """Get the currently logged-in user.

    Returns:
        User object if logged in, None otherwise.
    """
    tokens = load_credentials()
    if not tokens:
        return None

    # User data was stored during login - return cached user
    return load_user()


def is_logged_in() -> bool:
    """Check if user is currently logged in.

    Returns:
        True if logged in, False otherwise.
    """
    return load_credentials() is not None
