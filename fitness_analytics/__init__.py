"""Fitness Tracking Analytics — dependency-free fitness platform."""
from .api import FitnessAPI
from .errors import (DuplicateError, FitnessError, ImportExportError,
                     NotFoundError, StorageError, ValidationError)

__version__ = "1.0.0"
__all__ = ["FitnessAPI", "FitnessError", "ValidationError", "NotFoundError",
           "DuplicateError", "StorageError", "ImportExportError", "__version__"]
