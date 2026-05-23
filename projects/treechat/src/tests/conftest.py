"""Pytest configuration and shared fixtures for Treechat CLI tests."""

import time
from unittest.mock import MagicMock, patch

import pytest

from treechat.credentials import Tokens, User


# =============================================================================
# Auth Token Fixtures
# =============================================================================

@pytest.fixture
def auth_tokens():
    """Mock authentication tokens for testing."""
    return Tokens(
        access_token="test_access_token_abc123",
        client="test_client_xyz",
        expiry=str(int(time.time()) + 3600),  # 1 hour from now
        uid="test@example.com",
    )


@pytest.fixture
def expired_auth_tokens():
    """Mock expired authentication tokens."""
    return Tokens(
        access_token="expired_access_token",
        client="test_client",
        expiry=str(int(time.time()) - 3600),  # 1 hour ago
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


# =============================================================================
# API Client Fixtures
# =============================================================================

@pytest.fixture
def mock_credentials(auth_tokens, auth_user):
    """Mock credential loading."""
    with patch("treechat.client.load_credentials", return_value=auth_tokens), \
         patch("treechat.client.load_user", return_value=auth_user):
        yield


@pytest.fixture
def api_client(mock_credentials, auth_tokens, auth_user):
    """Create a TreechatClient with mocked credentials."""
    from treechat.client import TreechatClient
    client = TreechatClient(tokens=auth_tokens, user_id=auth_user.user_id)
    yield client
    client.close()


@pytest.fixture
def api_client_no_auth():
    """Create a TreechatClient without authentication."""
    from treechat.client import TreechatClient
    client = TreechatClient(tokens=None, user_id=None)
    yield client
    client.close()


# =============================================================================
# Mock HTTP Response Fixtures
# =============================================================================

@pytest.fixture
def mock_response():
    """Factory for creating mock HTTP responses."""
    def _make_response(status_code=200, json_data=None, text=None):
        response = MagicMock()
        response.status_code = status_code
        response.json.return_value = json_data or {}
        response.text = text or ""
        response.raise_for_status = MagicMock()
        if status_code >= 400:
            response.raise_for_status.side_effect = Exception(f"HTTP {status_code}")
        return response
    return _make_response


# =============================================================================
# Sample Data Fixtures
# =============================================================================

@pytest.fixture
def sample_quest():
    """Sample quest data."""
    return {
        "quest": {
            "id": "quest_abc123",
            "title": "Test Quest",
            "content": "This is a test quest content",
            "user_id": "user_123",
            "space_id": "space_default",
            "created_at": "2026-03-26T10:00:00Z",
            "updated_at": "2026-03-26T10:00:00Z",
            "likes_count": 5,
            "answers_count": 2,
        }
    }


@pytest.fixture
def sample_answer():
    """Sample answer data."""
    return {
        "answer": {
            "id": "answer_xyz789",
            "quest_id": "quest_abc123",
            "user_id": "user_456",
            "content": "This is a test answer",
            "created_at": "2026-03-26T11:00:00Z",
            "updated_at": "2026-03-26T11:00:00Z",
            "upvalue_sats": 0,
        }
    }


@pytest.fixture
def sample_user_profile():
    """Sample user profile data."""
    return {
        "user": {
            "id": "user_123",
            "username": "testuser",
            "display_name": "Test User",
            "bio": "A test user for unit testing",
            "email": "test@example.com",
            "followers_count": 42,
            "following_count": 10,
            "quests_count": 5,
            "created_at": "2026-01-01T00:00:00Z",
        }
    }


@pytest.fixture
def sample_feed():
    """Sample feed response."""
    return {
        "quests": [
            {
                "id": "quest_1",
                "title": "First Quest",
                "content": "Content of first quest",
                "user_id": "user_1",
            },
            {
                "id": "quest_2",
                "title": "Second Quest",
                "content": "Content of second quest",
                "user_id": "user_2",
            },
        ],
        "meta": {
            "total": 2,
            "limit": 20,
            "offset": 0,
        }
    }


@pytest.fixture
def sample_upvalue_response():
    """Sample BSV upvalue response."""
    return {
        "success": True,
        "tx_id": "mock_tx_id_123456",
        "satoshis": 1000,
        "answer_id": "answer_xyz789",
    }
