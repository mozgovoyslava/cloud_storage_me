from dataclasses import dataclass


@dataclass(eq=False)
class AppError(Exception):
    """Base Error."""

    title = "An app error occurred"


class DomainError(AppError):
    """Base Domain Error."""

    title = "A domain error occurred"
