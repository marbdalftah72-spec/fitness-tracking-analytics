"""Typed exceptions for the platform."""


class FitnessError(Exception):
    """Base error."""


class ValidationError(FitnessError, ValueError):
    """Raised when input fails validation."""


class NotFoundError(FitnessError, KeyError):
    """Raised when an entity does not exist."""


class DuplicateError(FitnessError, ValueError):
    """Raised on duplicate identifiers."""


class StorageError(FitnessError, IOError):
    """Raised on persistence failures."""


class ImportExportError(FitnessError, ValueError):
    """Raised on malformed import/export data."""
