"""Custom exceptions for Treechat CLI."""


class TreechatError(Exception):
    """Base exception for Treechat CLI."""
    pass


class AuthError(TreechatError):
    """Authentication related errors."""
    pass


class ConfigError(TreechatError):
    """Configuration related errors."""
    pass


class ApiError(TreechatError):
    """API related errors."""
    pass
