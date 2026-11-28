"""Public API for tiny_x11_selection_target.

This module re-exports the handful of names most callers need so that
``from tiny_x11_selection_target import ...`` works without reaching into
``core``.
"""

from .core import (
    MIME_TO_TARGET,
    TARGET_TO_MIME,
    UnknownTargetError,
    UnknownMimeError,
    mime_to_target,
    target_to_mime,
)

__all__ = [
    "MIME_TO_TARGET",
    "TARGET_TO_MIME",
    "UnknownTargetError",
    "UnknownMimeError",
    "mime_to_target",
    "target_to_mime",
]
