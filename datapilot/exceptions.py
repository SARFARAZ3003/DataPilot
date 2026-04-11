"""Custom exception definitions for DataPilot."""

class DataPilotError(Exception):
    """Base exception for all DataPilot errors."""
    pass

class ConnectionError(DataPilotError):
    """Raised when a data connector fails to establish or maintain a connection."""
    pass

class QueryError(DataPilotError):
    """Raised when a query fails to execute or parse properly."""
    pass

class ValidationError(DataPilotError):
    """Raised when data or query validation rules fail."""
    pass

class PrivacyError(DataPilotError):
    """Raised when privacy rules are violated (e.g., PII detected without authorization)."""
    pass
