"""Centralized exception hierarchy for DevIABot."""


class DevIABotError(Exception):
    """Base exception for all DevIABot errors."""


class ConfigurationError(DevIABotError):
    """Raised when configuration loading or validation fails."""


class ProviderError(DevIABotError):
    """Raised when an external AI provider call fails or returns invalid data."""


class IngestionError(DevIABotError):
    """Raised when document extraction, chunking, or indexing fails."""


class RetrievalError(DevIABotError):
    """Raised when lexical, vector, or hybrid retrieval fails."""


class PlanningError(DevIABotError):
    """Raised when project planning state or validation fails."""


class HarnessError(DevIABotError):
    """Raised when Harness generation or export fails."""


class EvaluationError(DevIABotError):
    """Raised when RAG evaluation or reporting fails."""
