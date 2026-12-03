"""Exceptions that callers can handle at application boundaries."""


class ApplicationError(Exception):
    """Base class for expected application failures."""


class ConfigError(ApplicationError, ValueError):
    """The configuration file could not be read or validated."""


class LoggingSetupError(ApplicationError):
    """The application's file logger could not be initialized."""
