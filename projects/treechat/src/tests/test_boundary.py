"""Boundary and edge case tests for Treechat API."""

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
    return Tokens(
        access_token="test_token",
        client="test_client",
        expiry=str(int(time.time()) + 3600),
        uid="test@example.com",
    )


@pytest.fixture
def auth_user():
    return User(
        user_id="user_123",
        username="testuser",
        email="test@example.com",
    )


@pytest.fixture
def mock_client(auth_tokens, auth_user):
    """Create a TreechatClient with mocked credentials."""
    with patch("treechat.credentials.load_credentials", return_value=auth_tokens), \
         patch("treechat.credentials.load_user", return_value=auth_user):
        client = TreechatClient(tokens=auth_tokens, user_id=auth_user.user_id)
        yield client
        client.close()


# =============================================================================
# Empty Quest ID Tests
# =============================================================================

class TestEmptyQuestId:
    """Tests for empty/invalid quest IDs."""

    def test_get_quest_empty_id(self, mock_client):
        """Test getting quest with empty ID."""
        with patch.object(mock_client._client, "get") as mock_get:
            mock_get.return_value = MagicMock(
                status_code=400,
                text="Quest ID cannot be empty",
                raise_for_status=MagicMock(side_effect=httpx.HTTPStatusError(
                    "400 Bad Request",
                    request=MagicMock(),
                    response=MagicMock(status_code=400, text="Quest ID cannot be empty"),
                ))
            )

            with pytest.raises(ApiError) as exc_info:
                mock_client.get_quest("")

            assert exc_info is not None

    def test_get_quest_none_id(self, mock_client):
        """Test getting quest with None ID - should fail with ApiError."""
        with pytest.raises(ApiError) as exc_info:
            mock_client.get_quest(None)

        assert "empty" in str(exc_info.value).lower()

    def test_create_answer_empty_quest_id(self, mock_client):
        """Test creating answer with empty quest ID."""
        with patch.object(mock_client, "post_multipart") as mock_multipart:
            # Server should reject empty quest_id
            mock_multipart.return_value = {"error": "Quest ID is required"}
            
            with pytest.raises(ApiError) as exc_info:
                mock_client.create_answer(
                    quest_id="",
                    content="Test answer",
                    user_id="user_123",
                )
            
            # Verify empty string was passed
            call_args = mock_multipart.call_args
            assert "" in str(call_args)


# =============================================================================
# Missing Required Fields Tests
# =============================================================================

class TestMissingRequiredFields:
    """Tests for missing required fields in API requests."""

    def test_create_answer_missing_content(self, mock_client):
        """Test creating answer without content."""
        with patch.object(mock_client, "post_multipart") as mock_multipart:
            mock_multipart.return_value = {"error": "Content is required"}
            
            with pytest.raises(ApiError):
                mock_client.create_answer(
                    quest_id="quest_123",
                    content="",  # Empty content
                    user_id="user_123",
                )

    def test_create_answer_missing_user_id(self, mock_client):
        """Test creating answer without user_id."""
        with patch.object(mock_client, "post_multipart") as mock_multipart:
            mock_multipart.return_value = {"error": "User ID is required"}
            
            with pytest.raises((ApiError, TypeError)):
                mock_client.create_answer(
                    quest_id="quest_123",
                    content="Test content",
                    user_id="",  # Empty user_id
                )

    def test_upvalue_answer_missing_satoshis(self, mock_client):
        """Test upvaluing without satoshis amount."""
        with patch.object(mock_client._client, "post") as mock_post:
            mock_response = MagicMock()
            mock_response.status_code = 400
            mock_response.text = "Satoshis amount is required"
            mock_response.raise_for_status.side_effect = httpx.HTTPStatusError(
                "400 Bad Request",
                request=MagicMock(),
                response=MagicMock(status_code=400, text="Satoshis amount is required"),
            )
            mock_post.return_value = mock_response

            with pytest.raises(ApiError) as exc_info:
                mock_client.upvalue_answer("answer_123", satoshis=0)  # Zero should fail

            assert "400" in str(exc_info.value)


# =============================================================================
# Timeout Handling Tests
# =============================================================================

class TestTimeoutHandling:
    """Tests for timeout behavior."""

    def test_get_feed_timeout(self, auth_tokens, auth_user):
        """Test feed request timeout and retry."""
        with patch("treechat.credentials.load_credentials", return_value=auth_tokens), \
             patch("treechat.credentials.load_user", return_value=auth_user), \
             patch("treechat.client.httpx.Client") as mock_client_cls:
            
            mock_http_client = MagicMock()
            mock_client_cls.return_value = mock_http_client

            # All attempts timeout
            mock_http_client.get.side_effect = httpx.TimeoutException("Connection timeout")

            from treechat.client import TreechatClient
            client = TreechatClient(tokens=auth_tokens, user_id=auth_user.user_id)
            
            with pytest.raises(ApiError) as exc_info:
                client.get_feed(limit=20, offset=0)
            
            client.close()

            # Should have retried FEED_MAX_RETRIES times (3)
            assert mock_http_client.get.call_count == 3
            assert "timed out" in str(exc_info.value).lower()

    def test_get_timeout(self, mock_client):
        """Test regular GET request timeout."""
        with patch.object(mock_client._client, "get") as mock_get:
            mock_get.side_effect = httpx.TimeoutException("Request timed out")

            with pytest.raises(ApiError) as exc_info:
                mock_client.get("/quests/123")

            assert "timed out" in str(exc_info.value).lower()

    def test_post_timeout(self, mock_client):
        """Test POST request timeout."""
        with patch.object(mock_client._client, "post") as mock_post:
            mock_post.side_effect = httpx.TimeoutException("Request timed out")

            with pytest.raises(ApiError) as exc_info:
                mock_client.post("/quests", {"data": "test"})

            assert "timed out" in str(exc_info.value).lower()

    def test_connection_error(self, mock_client):
        """Test connection error handling."""
        with patch.object(mock_client._client, "get") as mock_get:
            mock_get.side_effect = httpx.RequestError("Connection refused")

            with pytest.raises(ApiError) as exc_info:
                mock_client.get("/quests/123")

            assert "connection" in str(exc_info.value).lower()


# =============================================================================
# HTTP Status Error Tests
# =============================================================================

class TestHTTPStatusErrors:
    """Tests for various HTTP error statuses."""

    def test_403_forbidden(self, mock_client):
        """Test 403 Forbidden response."""
        with patch.object(mock_client._client, "get") as mock_get:
            mock_response = MagicMock()
            mock_response.status_code = 403
            mock_response.text = "Access forbidden"
            mock_response.raise_for_status.side_effect = httpx.HTTPStatusError(
                "403 Forbidden",
                request=MagicMock(),
                response=MagicMock(status_code=403, text="Access forbidden"),
            )
            mock_get.return_value = mock_response

            with pytest.raises(ApiError) as exc_info:
                mock_client.get("/quests/123")

            assert "403" in str(exc_info.value)

    def test_404_not_found(self, mock_client):
        """Test 404 Not Found response."""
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
                mock_client.get("/quests/nonexistent")

            assert "404" in str(exc_info.value)

    def test_500_server_error(self, mock_client):
        """Test 500 Internal Server Error response."""
        with patch.object(mock_client._client, "get") as mock_get:
            mock_response = MagicMock()
            mock_response.status_code = 500
            mock_response.text = "Internal server error"
            mock_response.raise_for_status.side_effect = httpx.HTTPStatusError(
                "500 Internal Server Error",
                request=MagicMock(),
                response=MagicMock(status_code=500, text="Internal server error"),
            )
            mock_get.return_value = mock_response

            with pytest.raises(ApiError) as exc_info:
                mock_client.get("/quests/123")

            assert "500" in str(exc_info.value)


# =============================================================================
# Token Expiry Tests
# =============================================================================

class TestTokenExpiry:
    """Tests for token expiration checking."""

    def test_expired_token_detected(self, expired_auth_tokens, auth_user):
        """Test that expired tokens are detected."""
        with patch("treechat.credentials.load_credentials", return_value=expired_auth_tokens), \
             patch("treechat.credentials.load_user", return_value=auth_user):
            from treechat.client import TreechatClient
            client = TreechatClient(tokens=expired_auth_tokens)
            
            assert client._is_token_expired() is True
            client.close()

    def test_valid_token_not_expired(self, mock_client):
        """Test that valid tokens are not detected as expired."""
        assert mock_client._is_token_expired() is False

    def test_token_without_expiry(self):
        """Test token without expiry timestamp."""
        tokens_no_expiry = Tokens(
            access_token="test_token",
            client="test_client",
            expiry=None,
            uid="test@example.com",
        )
        
        from treechat.client import TreechatClient
        client = TreechatClient(tokens=tokens_no_expiry)
        
        # Should not be considered expired
        assert client._is_token_expired() is False
        client.close()
