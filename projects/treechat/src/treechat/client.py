"""HTTP client for Treechat API and WhatsOnChain."""

import json
import time
import uuid
from datetime import datetime
from typing import Optional

import httpx

from .credentials import Tokens
from .delta import markdown_to_delta
from .exceptions import ApiError
from .multipart import build_multipart_formdata


BASE_URL = "https://knov-prod.onrender.com/api/v1"
WOC_BASE_URL = "https://api.whatsonchain.com/v1/bsv/main"

# Retry configuration for feed requests
FEED_TIMEOUT_SECONDS = 60.0
FEED_MAX_RETRIES = 3
FEED_RETRY_DELAY = 2.0  # seconds between retries


class WhatsOnChainClient:
    """Client for WhatsOnChain blockchain API."""
    
    def __init__(self):
        self.base_url = WOC_BASE_URL
        self._client = httpx.Client(timeout=30.0)
    
    def get_balance(self, address: str) -> dict:
        """Get blockchain balance for an address.
        
        Args:
            address: BSV address.
            
        Returns:
            {"confirmed": float, "unconfirmed": float} in BSV
        """
        url = f"{self.base_url}/address/{address}/balance"
        try:
            response = self._client.get(url)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            raise ApiError(f"WOC API error: {e.response.status_code}")
        except httpx.RequestError as e:
            raise ApiError(f"WOC connection error: {e}")
    
    def get_history(self, address: str) -> dict:
        """Get transaction history for an address.
        
        Args:
            address: BSV address.
            
        Returns:
            List of transactions.
        """
        url = f"{self.base_url}/address/{address}/history"
        try:
            response = self._client.get(url)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            raise ApiError(f"WOC API error: {e.response.status_code}")
        except httpx.RequestError as e:
            raise ApiError(f"WOC connection error: {e}")
    
    def close(self):
        """Close HTTP client."""
        self._client.close()


class TreechatClient:
    """HTTP client for Treechat API with token authentication."""

    def __init__(self, tokens: Optional[Tokens] = None, user_id: Optional[str] = None):
        """Initialize the API client.

        Args:
            tokens: Authentication tokens. If None, loads from saved credentials.
            user_id: The current user's ID (extracted from login).
        """
        # Auto-load tokens from saved credentials if none provided
        if tokens is None:
            from treechat.credentials import load_credentials
            tokens = load_credentials()
        # Auto-load user_id from saved user if not provided
        if user_id is None:
            from treechat.credentials import load_user
            user = load_user()
            if user:
                user_id = user.user_id
        self.tokens = tokens
        self.user_id = user_id
        self.base_url = BASE_URL
        self._client = httpx.Client(timeout=30.0)

    def _get_headers(self) -> dict:
        """Build headers for authenticated requests."""
        if self.tokens:
            return {
                "access-token": self.tokens.access_token,
                "client": self.tokens.client,
                "expiry": self.tokens.expiry,
                "uid": self.tokens.uid,
                "Content-Type": "application/json",
            }
        return {"Content-Type": "application/json"}

    def _is_token_expired(self) -> bool:
        """Check if the stored token is expired."""
        if not self.tokens or not self.tokens.expiry:
            return False
        try:
            expiry_ts = int(self.tokens.expiry)
            # Add 60 second buffer for clock skew
            return time.time() > (expiry_ts - 60)
        except (ValueError, TypeError):
            return False

    def get(self, path: str, retry_count: int = 0) -> dict:
        """Send GET request to the API.

        Args:
            path: API endpoint path (e.g., "/users/me")
            retry_count: Current retry attempt (for internal use).

        Returns:
            Response JSON data.

        Raises:
            ApiError: If the request fails.
        """
        url = f"{self.base_url}{path}"
        headers = self._get_headers()

        try:
            response = self._client.get(url, headers=headers)
            
            # Handle 401 - attempt token refresh once
            if response.status_code == 401 and retry_count == 0:
                from .auth import refresh_token
                from .credentials import load_credentials
                if refresh_token():
                    # Reload tokens and retry
                    self.tokens = load_credentials()
                    headers = self._get_headers()
                    response = self._client.get(url, headers=headers)
                else:
                    # Refresh failed - delete bad tokens and raise error
                    from .credentials import delete_credentials
                    delete_credentials()
                    raise ApiError("Authentication expired. Please login again.")
            
            response.raise_for_status()
            return response.json()
        except httpx.TimeoutException as e:
            # Retry logic for timeout on feed endpoint
            if "feed" in path and retry_count < FEED_MAX_RETRIES:
                retry_count += 1
                time.sleep(FEED_RETRY_DELAY)
                return self.get(path, retry_count=retry_count)
            raise ApiError(f"Request timed out after {FEED_MAX_RETRIES} retries. Server not responding. Try again later.")
        except httpx.HTTPStatusError as e:
            raise ApiError(f"API error: {e.response.status_code} - {e.response.text}")
        except httpx.RequestError as e:
            raise ApiError(f"Connection error: {e}")

    def post(self, path: str, data: dict, _retry_auth: bool = True) -> dict:
        """Send POST request to the API.

        Args:
            path: API endpoint path (e.g., "/auth/sign_in")
            data: JSON data to send.
            _retry_auth: Internal flag to prevent infinite recursion.

        Returns:
            Response JSON data.

        Raises:
            ApiError: If the request fails.
        """
        url = f"{self.base_url}{path}"
        headers = self._get_headers()

        try:
            response = self._client.post(url, json=data, headers=headers)
            
            # Handle 401 - attempt token refresh once
            if response.status_code == 401 and _retry_auth:
                from .auth import refresh_token
                if refresh_token():
                    # Reload tokens and retry
                    self.tokens = load_credentials()
                    return self.post(path, data, _retry_auth=False)
                else:
                    from .credentials import delete_credentials
                    delete_credentials()
                    raise ApiError("Authentication expired. Please login again.")
            
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            raise ApiError(f"API error: {e.response.status_code} - {e.response.text}")
        except httpx.RequestError as e:
            raise ApiError(f"Connection error: {e}")

    def post_multipart(self, path: str, fields: dict, _retry_auth: bool = True) -> dict:
        """Send POST request with multipart/form-data.

        Args:
            path: API endpoint path (e.g., "/quests")
            fields: Dictionary of form fields.
            _retry_auth: Internal flag to prevent infinite recursion.

        Returns:
            Response JSON data.

        Raises:
            ApiError: If the request fails.
        """
        url = f"{self.base_url}{path}"
        body, content_type = build_multipart_formdata(fields)
        
        # Build headers without Content-Type (set by multipart)
        headers = {k: v for k, v in self._get_headers().items() if k != "Content-Type"}

        try:
            response = self._client.post(url, content=body, headers={**headers, "Content-Type": content_type})
            
            # Handle 401 - attempt token refresh once
            if response.status_code == 401 and _retry_auth:
                from .auth import refresh_token
                if refresh_token():
                    # Reload tokens and retry
                    self.tokens = load_credentials()
                    return self.post_multipart(path, fields, _retry_auth=False)
                else:
                    from .credentials import delete_credentials
                    delete_credentials()
                    raise ApiError("Authentication expired. Please login again.")
            
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            raise ApiError(f"API error: {e.response.status_code} - {e.response.text}")
        except httpx.RequestError as e:
            raise ApiError(f"Connection error: {e}")

    def delete(self, path: str, _retry_auth: bool = True) -> dict:
        """Send DELETE request to the API.

        Args:
            path: API endpoint path (e.g., "/auth/sign_out")
            _retry_auth: Internal flag to prevent infinite recursion.

        Returns:
            Response JSON data.

        Raises:
            ApiError: If the request fails.
        """
        url = f"{self.base_url}{path}"
        headers = self._get_headers()

        try:
            response = self._client.delete(url, headers=headers)
            
            # Handle 401 - attempt token refresh once
            if response.status_code == 401 and _retry_auth:
                from .auth import refresh_token
                if refresh_token():
                    self.tokens = load_credentials()
                    return self.delete(path, _retry_auth=False)
                else:
                    from .credentials import delete_credentials
                    delete_credentials()
                    raise ApiError("Authentication expired. Please login again.")
            
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            raise ApiError(f"API error: {e.response.status_code} - {e.response.text}")
        except httpx.RequestError as e:
            raise ApiError(f"Connection error: {e}")

    def patch(self, path: str, data: dict, _retry_auth: bool = True) -> dict:
        """Send PATCH request to the API.

        Args:
            path: API endpoint path (e.g., "/notifications/{id}")
            data: JSON data to send.
            _retry_auth: Internal flag to prevent infinite recursion.

        Returns:
            Response JSON data.

        Raises:
            ApiError: If the request fails.
        """
        url = f"{self.base_url}{path}"
        headers = self._get_headers()

        try:
            response = self._client.patch(url, json=data, headers=headers)
            
            # Handle 401 - attempt token refresh once
            if response.status_code == 401 and _retry_auth:
                from .auth import refresh_token
                if refresh_token():
                    self.tokens = load_credentials()
                    return self.patch(path, data, _retry_auth=False)
                else:
                    from .credentials import delete_credentials
                    delete_credentials()
                    raise ApiError("Authentication expired. Please login again.")
            
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            raise ApiError(f"API error: {e.response.status_code} - {e.response.text}")
        except httpx.RequestError as e:
            raise ApiError(f"Connection error: {e}")

    def get_feed(self, limit: int = 20, offset: int = 0) -> dict:
        """Get the feed of quests.

        Args:
            limit: Number of quests to return.
            offset: Offset for pagination.

        Returns:
            Response with quests and meta info.
        """
        # Use longer timeout for feed (60s) with retry logic
        client = httpx.Client(timeout=FEED_TIMEOUT_SECONDS)
        url = f"{self.base_url}/feed?limit={limit}&offset={offset}"
        headers = self._get_headers()

        last_error = None
        for attempt in range(FEED_MAX_RETRIES):
            try:
                response = client.get(url, headers=headers)
                response.raise_for_status()
                client.close()
                return response.json()
            except httpx.TimeoutException:
                last_error = f"Feed request timed out (attempt {attempt + 1}/{FEED_MAX_RETRIES}). Server not responding."
                if attempt < FEED_MAX_RETRIES - 1:
                    time.sleep(FEED_RETRY_DELAY)
                continue
            except httpx.HTTPStatusError as e:
                client.close()
                raise ApiError(f"API error: {e.response.status_code} - {e.response.text}")
            except httpx.RequestError as e:
                last_error = f"Connection error: {e}"
                if attempt < FEED_MAX_RETRIES - 1:
                    time.sleep(FEED_RETRY_DELAY)
                continue

        client.close()
        raise ApiError(f"Feed request failed after {FEED_MAX_RETRIES} attempts. {last_error}")

    def create_quest(self, title: str, content: str, space_id: str) -> dict:
        """Create a new quest.

        Args:
            title: Quest title.
            content: Quest content.
            space_id: Space ID for the quest.

        Returns:
            Created quest data with 'quest' and 'id' fields.
        """
        fields = {
            'client_id': uuid.uuid4().hex,
            'id': uuid.uuid4().hex,
            'space_id': space_id,
            'public': 'true',
            'created_at': datetime.now().isoformat(),
            'updated_at': datetime.now().isoformat(),
            'parent_attributes[content]': title,
            'parent_attributes[delta_json]': json.dumps(markdown_to_delta(content)),
            'parent_attributes[created_at]': datetime.now().isoformat(),
            'parent_attributes[updated_at]': datetime.now().isoformat(),
        }
        result = self.post_multipart("/quests", fields)
        
        # Return full result with quest_id extracted
        if result and 'quest' in result:
            quest = result['quest']
            if quest and 'id' in quest:
                result['id'] = quest['id']
        
        return result

    def get_quest(self, quest_id: str) -> dict:
        """Get quest details.

        Args:
            quest_id: ID of the quest.

        Returns:
            Quest details with answers.

        Raises:
            ApiError: If quest_id is None or empty.
        """
        if quest_id is None or quest_id == "":
            raise ApiError("Quest ID cannot be empty")
        return self.get(f"/quests/{quest_id}")

    def like_quest(self, quest_id: str) -> dict:
        """Like a quest.

        Args:
            quest_id: ID of the quest to like.

        Returns:
            Response data.
        """
        return self.post(f"/quests/{quest_id}/actions", {"action": "like"})

    def unlike_quest(self, quest_id: str) -> dict:
        """Unlike a quest (remove like).

        Args:
            quest_id: ID of the quest to unlike.

        Returns:
            Response data.
        """
        return self.post(f"/quests/{quest_id}/actions", {"action": "unlike"})

    def upvalue_answer(self, answer_id: str, satoshis: int) -> dict:
        """Send BSV upvalue to an answer.

        Args:
            answer_id: ID of the answer to upvalue.
            satoshis: Amount in Satoshis (1 BSV = 100,000,000 sats).

        Returns:
            Response with transaction info.
        """
        payload = {
            "id": answer_id,
            "sats": satoshis,
            "is_boost": False,
            "upvalue_id": uuid.uuid4().hex,
        }
        return self.post(f"/answers/{answer_id}/bsv_upvalue", payload)

    def create_answer(self, quest_id: str, content: str, user_id: str) -> dict:
        """Create an answer to a quest.

        Args:
            quest_id: ID of the quest to answer.
            content: Answer content.
            user_id: ID of the answering user.

        Returns:
            Created answer data.

        Raises:
            ApiError: If quest_id, content, or user_id is missing/empty.
        """
        if not quest_id:
            raise ApiError("Quest ID is required")
        if not content:
            raise ApiError("Content is required")
        if not user_id:
            raise ApiError("User ID is required")
        fields = {
            'client_id': uuid.uuid4().hex,
            'id': uuid.uuid4().hex,
            'space_id': '936c7f2f-6831-4947-a550-dc6ebe1cdeee',  # Default space
            'quest_id': quest_id,
            'user_id': user_id,
            'content': content,
            'delta_json': json.dumps({"ops":[{"insert": content + "\n"}]}),
            'created_at': datetime.now().isoformat(),
            'updated_at': datetime.now().isoformat(),
            'archive': 'false',
        }
        return self.post_multipart("/answers", fields)

    # ========== Quest Methods ==========

    def update_quest(self, quest_id: str, title: str = None, content: str = None) -> dict:
        """Update an existing quest.

        Args:
            quest_id: ID of the quest to update.
            title: New title (optional).
            content: New content (optional).

        Returns:
            Updated quest data.
        """
        data = {}
        if title:
            data["parent_attributes[content]"] = title
        if content:
            data["parent_attributes[delta_json]"] = json.dumps(markdown_to_delta(content))
        return self.patch(f"/quests/{quest_id}", data)

    def delete_quest(self, quest_id: str) -> dict:
        """Delete a quest.

        Args:
            quest_id: ID of the quest to delete.

        Returns:
            Response data.
        """
        return self.delete(f"/quests/{quest_id}")

    # ========== Answer Methods ==========

    def update_answer(self, answer_id: str, content: str) -> dict:
        """Update an existing answer.

        Args:
            answer_id: ID of the answer to update.
            content: New content.

        Returns:
            Updated answer data.
        """
        data = {
            "parent_attributes[content]": content,
            "parent_attributes[delta_json]": json.dumps(markdown_to_delta(content)),
        }
        return self.patch(f"/answers/{answer_id}", data)

    def delete_answer(self, answer_id: str) -> dict:
        """Delete an answer.

        Args:
            answer_id: ID of the answer to delete.

        Returns:
            Response data.
        """
        return self.delete(f"/answers/{answer_id}")

    def close(self):
        """Close the HTTP client."""
        self._client.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

    # ========== BSV Wallet Methods ==========

    def get_bsv_address(self) -> dict:
        """Get the user's BSV wallet address.

        Returns:
            Response with address info.
        """
        return self.get("/bsv/address")

    def get_bsv_balance(self) -> dict:
        """Get the user's BSV balance from Treechat.

        Returns:
            Response with balance in BSV and satoshis.
        """
        return self.get("/bsv/balance")

    def ensure_wallet(self) -> dict:
        """Ensure user has a BSV wallet (creates if needed).

        Returns:
            Response with wallet info.
        """
        return self.get("/bsv/ensure-wallet")

    def send_bsv(self, to_address: str, amount_satoshis: int) -> dict:
        """Send BSV to an address.

        Args:
            to_address: Recipient BSV address.
            amount_satoshis: Amount to send in Satoshis.

        Returns:
            Response with transaction info.
        """
        return self.post("/bsv/send", {
            "to_address": to_address,
            "amount_satoshis": amount_satoshis,
        })

    # ========== User Profile Methods ==========

    def get_me(self) -> dict:
        """Get the current user's profile.
        
        Note: The /users/me endpoint returns 404 on this API.
        This method uses the stored user_id as workaround.

        Returns:
            Current user's profile data.
        """
        return self.get(f"/users/{self.user_id}")

    def get_my_profile(self) -> dict:
        """Get the current user's profile (alias for get_me)."""
        return self.get_me()

    def get_user_profile(self, user_id: str) -> dict:
        """Get a user's profile by ID.

        Args:
            user_id: ID of the user.

        Returns:
            User profile data.
        """
        return self.get(f"/users/{user_id}")

    def get_user_by_username(self, username: str) -> dict:
        """Get a user's profile by username.

        Args:
            username: Username of the user.

        Returns:
            User profile data.
        """
        return self.get(f"/users/{username}")

    def get_user_stats(self, username: str) -> dict:
        """Get aggregated stats for a user.

        Args:
            username: Username to get stats for.

        Returns:
            Aggregated user statistics.
        """
        return self.get(f"/users/{username}/stats")

    def follow_user(self, user_id: str) -> dict:
        """Follow a user.

        Args:
            user_id: ID of the user to follow.

        Returns:
            Response data.
        """
        return self.post(f"/users/{user_id}/follow", {})

    def unfollow_user(self, user_id: str) -> dict:
        """Unfollow a user.

        Args:
            user_id: ID of the user to unfollow.

        Returns:
            Response data.
        """
        return self.delete(f"/users/{user_id}/follow")

    # ========== Notifications Methods ==========

    def get_notifications(self, space_id: str) -> dict:
        """Get notifications for a space.

        Args:
            space_id: ID of the space to get notifications for.

        Returns:
            Response with notifications count.
        """
        return self.get(f"/notifications/count?space_id={space_id}")

    def get_notifications_count(self) -> dict:
        """Get unread notifications count.

        Returns:
            Response with count.
        """
        return self.get("/notifications/count")

    def mark_notification_read(self, notification_id: str) -> dict:
        """Mark a notification as read.

        Args:
            notification_id: ID of the notification.

        Returns:
            Response data.
        """
        return self.patch(f"/notifications/{notification_id}", {"read": True})

    def mark_all_notifications_read(self) -> dict:
        """Mark all notifications as read.

        Returns:
            Response data.
        """
        return self.patch("/notifications/read_all", {})

    # ========== Search Methods ==========

    def search(self, query: str):
        """Search is not available in this API version."""
        raise ApiError("Search is not available in this API version")

    # ========== Auth Methods ==========

    def sign_up(self, email: str, password: str, username: str = None) -> dict:
        """Create a new user account.

        Args:
            email: User's email address.
            password: User's password (min. 8 characters).
            username: Optional desired username.

        Returns:
            Response with user data and auth tokens.
        """
        data = {
            "email": email,
            "password": password,
            "password_confirmation": password,
        }
        if username:
            data["username"] = username
        return self.post("/auth/sign_up", data)

    # ========== Media Methods ==========

    # ========== Profile Methods ==========

    def update_my_profile(self, display_name: str = None, bio: str = None) -> dict:
        """Update the current user's profile.

        Args:
            display_name: New display name (optional).
            bio: New bio text (optional).

        Returns:
            Updated user profile data.
        """
        data = {}
        if display_name is not None:
            data["display_name"] = display_name
        if bio is not None:
            data["bio"] = bio
        return self.patch("/users/me", data)

    # ========== Block/Unblock Methods ==========

    def block_user(self, user_id: str) -> dict:
        """Block a user.

        Args:
            user_id: ID of the user to block.

        Returns:
            Response data.
        """
        return self.post(f"/users/{user_id}/block", {})

    def unblock_user(self, user_id: str) -> dict:
        """Unblock a user.

        Args:
            user_id: ID of the user to unblock.

        Returns:
            Response data.
        """
        return self.delete(f"/users/{user_id}/block")

    def get_blocked_users(self, limit: int = 50, offset: int = 0) -> dict:
        """Get list of blocked users.

        Args:
            limit: Number of results to return (default: 50).
            offset: Offset for pagination (default: 0).

        Returns:
            Response with blocked users list.
        """
        return self.get(f"/users/me/blocked?limit={limit}&offset={offset}")

    # ========== Bookmark Methods ==========

    def get_bookmarks(self, limit: int = 50, offset: int = 0) -> dict:
        """Get user's bookmarked quests.

        Args:
            limit: Number of results to return (default: 50).
            offset: Offset for pagination (default: 0).

        Returns:
            Response with bookmarked quests.
        """
        return self.get(f"/bookmarks?limit={limit}&offset={offset}")

    def add_bookmark(self, quest_id: str) -> dict:
        """Bookmark a quest.

        Args:
            quest_id: ID of the quest to bookmark.

        Returns:
            Response data.
        """
        return self.post(f"/quests/{quest_id}/bookmark", {})

    def remove_bookmark(self, quest_id: str) -> dict:
        """Remove bookmark from a quest.

        Args:
            quest_id: ID of the quest to unbookmark.

        Returns:
            Response data.
        """
        return self.delete(f"/quests/{quest_id}/bookmark")

    # ========== Notification Settings Methods ==========

    def get_notification_settings(self) -> dict:
        """Get user's notification settings.

        Returns:
            Response with notification settings.
        """
        return self.get("/users/me/notification_settings")

    def update_notification_settings(self, settings: dict) -> dict:
        """Update user's notification settings.

        Args:
            settings: Dictionary with notification settings to update.

        Returns:
            Updated notification settings.
        """
        return self.patch("/users/me/notification_settings", settings)

    # ========== Media Gallery Methods ==========

    def get_my_media(self, limit: int = 50, offset: int = 0) -> dict:
        """Get user's uploaded media.

        Args:
            limit: Number of results to return (default: 50).
            offset: Offset for pagination (default: 0).

        Returns:
            Response with media list.
        """
        return self.get(f"/users/me/media?limit={limit}&offset={offset}")

    def upload_media(self, file_path: str, caption: str = None) -> dict:
        """Upload an image or video.

        Args:
            file_path: Path to the file to upload.
            caption: Optional caption/description.

        Returns:
            Response with media_id, url, and type.
        """
        import os
        filename = os.path.basename(file_path)
        ext = os.path.splitext(filename)[1].lower()
        
        # Determine media type
        image_exts = ['.jpg', '.jpeg', '.png', '.gif', '.webp']
        video_exts = ['.mp4', '.mov', '.webm']
        
        if ext in image_exts:
            media_type = "image"
        elif ext in video_exts:
            media_type = "video"
        else:
            raise ApiError(f"Unsupported file format: {ext}. Supported: jpg, jpeg, png, gif, webp, mp4, mov, webm")
        
        fields = {
            'media[type]': media_type,
        }
        if caption:
            fields['media[caption]'] = caption
        
        # Read file and add as binary data
        with open(file_path, 'rb') as f:
            file_data = f.read()
        
        # Build multipart form with file
        boundary = uuid.uuid4().hex
        body = b""
        for key, value in fields.items():
            body += f"--{boundary}\r\nContent-Disposition: form-data; name=\"{key}\"\r\n\r\n{value}\r\n".encode()
        body += f"--{boundary}\r\nContent-Disposition: form-data; name=\"media[file]\"; filename=\"{filename}\"\r\nContent-Type: application/octet-stream\r\n\r\n".encode()
        body += file_data
        body += f"\r\n--{boundary}--\r\n".encode()
        
        content_type = f"multipart/form-data; boundary={boundary}"
        
        # Build headers without Content-Type (set by multipart)
        headers = {k: v for k, v in self._get_headers().items() if k != "Content-Type"}
        
        url = f"{self.base_url}/media"
        try:
            response = self._client.post(url, content=body, headers={**headers, "Content-Type": content_type})
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            raise ApiError(f"API error: {e.response.status_code} - {e.response.text}")
        except httpx.RequestError as e:
            raise ApiError(f"Connection error: {e}")

    # ========== STUB: OAuth Methods (Phase 3) ==========
    # NOTE: OAuth endpoints not confirmed in actual API - stub implementation

    def get_oauth_providers(self) -> dict:
        """STUB - OAuth providers not available in API."""
        raise ApiError("OAuth is not available in this API version")

    def initiate_oauth(self, provider: str) -> dict:
        """STUB - OAuth flow not available in API."""
        raise ApiError("OAuth is not available in this API version")

    def handle_oauth_callback(self, provider: str, code: str, state: str = None) -> dict:
        """STUB - OAuth callback not available in API."""
        raise ApiError("OAuth is not available in this API version")

    # ========== STUB: 2FA Methods (Phase 3) ==========
    # NOTE: 2FA endpoints not confirmed in actual API - stub implementation

    def get_2fa_status(self) -> dict:
        """STUB - 2FA status not available in API."""
        raise ApiError("2FA is not available in this API version")

    def enable_2fa(self, method: str = "totp") -> dict:
        """STUB - 2FA enable not available in API."""
        raise ApiError("2FA is not available in this API version")

    def verify_2fa_setup(self, code: str) -> dict:
        """STUB - 2FA verify not available in API."""
        raise ApiError("2FA is not available in this API version")

    def disable_2fa(self, password: str) -> dict:
        """STUB - 2FA disable not available in API."""
        raise ApiError("2FA is not available in this API version")

    # ========== STUB: API Keys Methods (Phase 3) ==========
    # NOTE: API Keys endpoints not confirmed in actual API - stub implementation

    def get_api_keys(self, limit: int = 50, offset: int = 0) -> dict:
        """STUB - API keys not available in API."""
        raise ApiError("API Keys are not available in this API version")

    def create_api_key(self, name: str, expires_in: int = None) -> dict:
        """STUB - API key creation not available in API."""
        raise ApiError("API Keys are not available in this API version")

    def revoke_api_key(self, key_id: str) -> dict:
        """STUB - API key revocation not available in API."""
        raise ApiError("API Keys are not available in this API version")

    # ========== STUB: Webhook Methods (Phase 3) ==========
    # NOTE: Webhook endpoints not confirmed in actual API - stub implementation

    def get_webhooks(self, limit: int = 50, offset: int = 0) -> dict:
        """STUB - Webhooks not available in API."""
        raise ApiError("Webhooks are not available in this API version")

    def add_webhook(self, url: str, events: list = None, secret: str = None) -> dict:
        """STUB - Webhook creation not available in API."""
        raise ApiError("Webhooks are not available in this API version")

    def remove_webhook(self, webhook_id: str) -> dict:
        """STUB - Webhook removal not available in API."""
        raise ApiError("Webhooks are not available in this API version")

    def test_webhook(self, webhook_id: str) -> dict:
        """STUB - Webhook testing not available in API."""
        raise ApiError("Webhooks are not available in this API version")

    # ========== STUB: Team/Organization Methods (Phase 3) ==========
    # NOTE: Team endpoints not confirmed in actual API - stub implementation

    def get_teams(self, limit: int = 50, offset: int = 0) -> dict:
        """STUB - Teams not available in API."""
        raise ApiError("Teams are not available in this API version")

    def create_team(self, name: str, description: str = None) -> dict:
        """STUB - Team creation not available in API."""
        raise ApiError("Teams are not available in this API version")

    def get_team(self, team_id: str) -> dict:
        """STUB - Team details not available in API."""
        raise ApiError("Teams are not available in this API version")

    def update_team(self, team_id: str, name: str = None, description: str = None) -> dict:
        """STUB - Team update not available in API."""
        raise ApiError("Teams are not available in this API version")

    def delete_team(self, team_id: str) -> dict:
        """STUB - Team deletion not available in API."""
        raise ApiError("Teams are not available in this API version")

    def invite_team_member(self, team_id: str, email: str, role: str = "member") -> dict:
        """STUB - Team invitation not available in API."""
        raise ApiError("Teams are not available in this API version")

    def get_team_members(self, team_id: str) -> dict:
        """STUB - Team members not available in API."""
        raise ApiError("Teams are not available in this API version")

    def remove_team_member(self, team_id: str, user_id: str) -> dict:
        """STUB - Team member removal not available in API."""
        raise ApiError("Teams are not available in this API version")

    def update_team_member_role(self, team_id: str, user_id: str, role: str) -> dict:
        """STUB - Team role update not available in API."""
        raise ApiError("Teams are not available in this API version")

    # ========== STUB: Analytics Methods (Phase 3) ==========
    # NOTE: Analytics endpoints not confirmed in actual API - stub implementation

    def get_analytics(self, period: str = "30d") -> dict:
        """STUB - Analytics not available in API."""
        raise ApiError("Analytics are not available in this API version")

    def get_analytics_quests(self, period: str = "30d") -> dict:
        """STUB - Quest analytics not available in API."""
        raise ApiError("Analytics are not available in this API version")

    def get_analytics_engagement(self, period: str = "30d") -> dict:
        """STUB - Engagement analytics not available in API."""
        raise ApiError("Analytics are not available in this API version")

    # ========== Quest Tags Methods (Phase 3) ==========
    # NOTE: Tags endpoints may exist in API (not documented but possible)

    def get_quest_tags(self, quest_id: str) -> dict:
        """Get tags for a quest.

        Args:
            quest_id: ID of the quest.

        Returns:
            Response with list of tags.
        """
        return self.get(f"/quests/{quest_id}/tags")

    def add_quest_tag(self, quest_id: str, tag: str) -> dict:
        """Add a tag to a quest.

        Args:
            quest_id: ID of the quest.
            tag: Tag name to add.

        Returns:
            Response with updated tags.
        """
        return self.post(f"/quests/{quest_id}/tags", {"tag": tag})

    def remove_quest_tag(self, quest_id: str, tag: str) -> dict:
        """Remove a tag from a quest.

        Args:
            quest_id: ID of the quest.
            tag: Tag name to remove.

        Returns:
            Response with updated tags.
        """
        return self.delete(f"/quests/{quest_id}/tags/{tag}")

    # ========== Quest Pin Methods (Phase 3) ==========
    # NOTE: Pin endpoints may exist in API (not documented but possible)

    def pin_quest(self, quest_id: str) -> dict:
        """Pin a quest to the top of the feed.

        Args:
            quest_id: ID of the quest to pin.

        Returns:
            Response confirming pin.
        """
        return self.post(f"/quests/{quest_id}/pin", {})

    def unpin_quest(self, quest_id: str) -> dict:
        """Unpin a quest.

        Args:
            quest_id: ID of the quest to unpin.

        Returns:
            Response confirming unpin.
        """
        return self.delete(f"/quests/{quest_id}/pin")
