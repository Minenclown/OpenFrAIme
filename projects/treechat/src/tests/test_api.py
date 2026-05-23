"""Tests for Treechat API endpoints."""

import time
from unittest.mock import MagicMock, patch

import pytest
import httpx

from treechat.client import TreechatClient
from treechat.credentials import Tokens, User
from treechat.exceptions import ApiError


# =============================================================================
# Fixtures
# =============================================================================

@pytest.fixture
def auth_tokens():
    """Mock authentication tokens."""
    return Tokens(
        access_token="test_access_token",
        client="test_client",
        expiry=str(int(time.time()) + 3600),
        uid="test@example.com",
    )


@pytest.fixture
def auth_user():
    """Mock authenticated user."""
    return User(
        user_id="user_123",
        username="testuser",
        email="test@example.com",
    )


@pytest.fixture
def mock_client(auth_tokens, auth_user):
    """Create a TreechatClient with mocked credentials."""
    # Note: load_credentials is imported locally in api.py methods
    # so we patch it in treechat.credentials where it's defined
    with patch("treechat.credentials.load_credentials", return_value=auth_tokens), \
         patch("treechat.credentials.load_user", return_value=auth_user):
        client = TreechatClient(tokens=auth_tokens, user_id=auth_user.user_id)
        yield client
        client.close()


# =============================================================================
# Quest Tests
# =============================================================================

class TestGetQuests:
    """Tests for getting quests (via get_quest method)."""

    def test_get_quest_success(self, mock_client, sample_quest):
        """Test successfully fetching a quest."""
        with patch.object(mock_client._client, "get") as mock_get:
            mock_response = MagicMock()
            mock_response.status_code = 200
            mock_response.json.return_value = sample_quest
            mock_response.raise_for_status = MagicMock()
            mock_get.return_value = mock_response

            result = mock_client.get_quest("quest_abc123")

            assert "quest" in result
            assert result["quest"]["id"] == "quest_abc123"
            mock_get.assert_called_once()

    def test_get_quest_not_found(self, mock_client):
        """Test fetching a non-existent quest returns 404."""
        with patch.object(mock_client._client, "get") as mock_get:
            mock_response = MagicMock()
            mock_response.status_code = 404
            mock_response.text = "Quest not found"
            mock_response.raise_for_status.side_effect = httpx.HTTPStatusError(
                "404 Not Found",
                request=MagicMock(),
                response=MagicMock(status_code=404, text="Quest not found"),
            )
            mock_get.return_value = mock_response

            with pytest.raises(ApiError) as exc_info:
                mock_client.get_quest("nonexistent_quest")

            assert "404" in str(exc_info.value)


# =============================================================================
# Answer Tests
# =============================================================================

class TestCreateAnswer:
    """Tests for creating answers."""

    def test_create_answer_success(self, mock_client, sample_answer):
        """Test successfully creating an answer."""
        with patch.object(mock_client._client, "post") as mock_post:
            mock_response = MagicMock()
            mock_response.status_code = 201
            mock_response.json.return_value = sample_answer
            mock_response.raise_for_status = MagicMock()
            mock_post.return_value = mock_response

            # Mock the multipart post
            with patch.object(mock_client, "post_multipart") as mock_multipart:
                mock_multipart.return_value = sample_answer

                result = mock_client.create_answer(
                    quest_id="quest_abc123",
                    content="This is a test answer",
                    user_id="user_456",
                )

                assert "answer" in result
                mock_multipart.assert_called_once()

    def test_create_answer_empty_quest_id(self, mock_client):
        """Test creating answer with empty quest_id."""
        with patch.object(mock_client, "post_multipart") as mock_multipart:
            mock_multipart.return_value = {"error": "Quest not found"}
            
            with pytest.raises(ApiError):
                mock_client.create_answer(
                    quest_id="",
                    content="This is a test answer",
                    user_id="user_456",
                )


# =============================================================================
# Upvalue Tests
# =============================================================================

class TestUpvalueAnswer:
    """Tests for upvaluing answers."""

    def test_upvalue_answer_success(self, mock_client, sample_upvalue_response):
        """Test successfully upvaluing an answer."""
        with patch.object(mock_client._client, "post") as mock_post:
            mock_response = MagicMock()
            mock_response.status_code = 200
            mock_response.json.return_value = sample_upvalue_response
            mock_response.raise_for_status = MagicMock()
            mock_post.return_value = mock_response

            result = mock_client.upvalue_answer("answer_xyz789", 1000)

            assert result["success"] is True
            assert result["satoshis"] == 1000
            mock_post.assert_called_once()

    def test_upvalue_answer_invalid_amount(self, mock_client):
        """Test upvaluing with invalid satoshi amount."""
        with patch.object(mock_client._client, "post") as mock_post:
            mock_response = MagicMock()
            mock_response.status_code = 400
            mock_response.text = "Invalid satoshi amount"
            mock_response.raise_for_status.side_effect = httpx.HTTPStatusError(
                "400 Bad Request",
                request=MagicMock(),
                response=MagicMock(status_code=400, text="Invalid satoshi amount"),
            )
            mock_post.return_value = mock_response

            with pytest.raises(ApiError) as exc_info:
                mock_client.upvalue_answer("answer_xyz789", -100)

            assert "400" in str(exc_info.value)


# =============================================================================
# Profile Tests
# =============================================================================

class TestGetMyProfile:
    """Tests for getting user profile."""

    def test_get_my_profile_success(self, mock_client, sample_user_profile):
        """Test successfully fetching own profile."""
        with patch.object(mock_client._client, "get") as mock_get:
            mock_response = MagicMock()
            mock_response.status_code = 200
            mock_response.json.return_value = sample_user_profile
            mock_response.raise_for_status = MagicMock()
            mock_get.return_value = mock_response

            result = mock_client.get_my_profile()

            assert "user" in result
            assert result["user"]["id"] == "user_123"
            mock_get.assert_called_once()

    def test_get_my_profile_uses_user_id(self, mock_client, auth_user):
        """Test that get_my_profile uses stored user_id instead of /users/me."""
        with patch.object(mock_client._client, "get") as mock_get:
            mock_response = MagicMock()
            mock_response.status_code = 200
            mock_response.json.return_value = {"user": {"id": auth_user.user_id}}
            mock_response.raise_for_status = MagicMock()
            mock_get.return_value = mock_response

            mock_client.get_my_profile()

            # Verify the endpoint uses user_id
            call_args = mock_get.call_args
            assert f"/users/{auth_user.user_id}" in call_args[0][0]


# =============================================================================
# Token Refresh Tests
# =============================================================================

class TestTokenRefresh:
    """Tests for automatic token refresh on 401."""

    def test_401_refresh_success(self, auth_tokens, auth_user, sample_user_profile):
        """Test that 401 triggers token refresh and retry."""
        # Track calls to simulate: 1st fails with 401, 2nd succeeds
        call_count = 0

        with patch("treechat.credentials.load_credentials", return_value=auth_tokens), \
             patch("treechat.credentials.load_user", return_value=auth_user), \
             patch("treechat.credentials.delete_credentials"):

            client = TreechatClient(tokens=auth_tokens, user_id=auth_user.user_id)

            def mock_get(*args, **kwargs):
                nonlocal call_count
                call_count += 1
                if call_count == 1:
                    # First call returns 401
                    mock_response = MagicMock()
                    mock_response.status_code = 401
                    return mock_response
                else:
                    # Second call succeeds
                    mock_response = MagicMock()
                    mock_response.status_code = 200
                    mock_response.json.return_value = sample_user_profile
                    mock_response.raise_for_status = MagicMock()
                    return mock_response

            with patch.object(client._client, "get", side_effect=mock_get), \
                 patch("treechat.auth.refresh_token") as mock_refresh:
                mock_refresh.return_value = True

                result = client.get_my_profile()

            # Verify refresh was called
            mock_refresh.assert_called_once()
            assert result["user"]["id"] == "user_123"
            client.close()

    def test_401_refresh_failure(self, auth_tokens, auth_user):
        """Test that failed refresh raises ApiError."""
        with patch("treechat.credentials.load_credentials", return_value=auth_tokens), \
             patch("treechat.credentials.load_user", return_value=auth_user), \
             patch("treechat.credentials.delete_credentials") as mock_delete, \
             patch("treechat.auth.refresh_token") as mock_refresh:

            client = TreechatClient(tokens=auth_tokens, user_id=auth_user.user_id)

            mock_response = MagicMock()
            mock_response.status_code = 401
            mock_response.raise_for_status.side_effect = httpx.HTTPStatusError(
                "401 Unauthorized",
                request=MagicMock(),
                response=MagicMock(status_code=401),
            )

            with patch.object(client._client, "get", return_value=mock_response):
                mock_refresh.return_value = False  # Refresh fails

                with pytest.raises(ApiError) as exc_info:
                    client.get_my_profile()

                assert "login again" in str(exc_info.value).lower()
                mock_delete.assert_called_once()
            client.close()

    def test_401_without_auth(self, auth_user):
        """Test that 401 on unauthenticated client raises error."""
        with patch("treechat.credentials.load_credentials", return_value=None), \
             patch("treechat.credentials.load_user", return_value=auth_user):
            client = TreechatClient(tokens=None, user_id=auth_user.user_id)

            with patch.object(client._client, "get") as mock_get:
                mock_response = MagicMock()
                mock_response.status_code = 401
                mock_response.raise_for_status.side_effect = httpx.HTTPStatusError(
                    "401 Unauthorized",
                    request=MagicMock(),
                    response=MagicMock(status_code=401),
                )
                mock_get.return_value = mock_response

                # Should raise error (no refresh possible without stored password)
                with pytest.raises(ApiError):
                    client.get_my_profile()
            client.close()


# =============================================================================
# Feed Tests
# =============================================================================

class TestFeed:
    """Tests for feed endpoint."""

    def test_get_feed_success(self, auth_tokens, auth_user, sample_feed):
        """Test successfully fetching feed."""
        with patch("treechat.credentials.load_credentials", return_value=auth_tokens), \
             patch("treechat.credentials.load_user", return_value=auth_user), \
             patch("treechat.client.httpx.Client") as mock_client_cls:
            
            mock_http_client = MagicMock()
            mock_client_cls.return_value = mock_http_client

            mock_response = MagicMock()
            mock_response.status_code = 200
            mock_response.json.return_value = sample_feed
            mock_response.raise_for_status = MagicMock()
            mock_http_client.get.return_value = mock_response

            from treechat.client import TreechatClient
            client = TreechatClient(tokens=auth_tokens, user_id=auth_user.user_id)
            result = client.get_feed(limit=20, offset=0)
            client.close()

            assert "quests" in result
            assert len(result["quests"]) == 2
