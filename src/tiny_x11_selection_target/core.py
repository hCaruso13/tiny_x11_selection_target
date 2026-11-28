"""Translate between X11 selection target atom names and MIME types.

The X11 clipboard/selection protocol identifies the requested data format with
an *atom name* such as ``UTF8_STRING`` or ``COMPOUND_TEXT``. Modern toolkits
speak MIME types such as ``text/plain;charset=utf-8``. This module provides a
small, dependency-free table and two lookup functions.

Design decision: the mapping is many-to-one in the MIME direction. Several
X11 targets (``UTF8_STRING``, ``COMPOUND_TEXT``, ``TEXT``, ``STRING``) all
describe textual payloads, and callers usually want a single canonical MIME
type for each. We therefore map every target to exactly one MIME type, and
:func:`mime_to_target` returns the *preferred* target for that MIME type.
This keeps both directions total and deterministic rather than trying to
preserve a one-to-one bijection that the protocol does not actually have.
"""

from __future__ import annotations

from typing import Dict, Final

__all__ = [
    "MIME_TO_TARGET",
    "TARGET_TO_MIME",
    "UnknownTargetError",
    "UnknownMimeError",
    "mime_to_target",
    "target_to_mime",
]


class UnknownTargetError(ValueError):
    """Raised when an X11 target atom name is not in our table."""


class UnknownMimeError(ValueError):
    """Raised when a MIME type is not in our table."""


# The canonical mapping. Keys are the X11 target atom names as they appear on
# the wire; values are the MIME types we consider equivalent. The MIME types
# include the charset parameter where the target name implies one, because a
# bare ``text/plain`` is ambiguous once it reaches an application.
TARGET_TO_MIME: Final[Dict[str, str]] = {
    "UTF8_STRING": "text/plain;charset=utf-8",
    "COMPOUND_TEXT": "text/plain;charset=iso-2022-jp",
    "TEXT": "text/plain;charset=iso-8859-1",
    "STRING": "text/plain;charset=iso-8859-1",
}

# Inverse view. Built once at import time. When two targets share a MIME type
# (as TEXT and STRING do) the first target in insertion order wins, so the
# mapping is stable across runs and Python versions.
MIME_TO_TARGET: Final[Dict[str, str]] = {}
for _target, _mime in TARGET_TO_MIME.items():
    MIME_TO_TARGET.setdefault(_mime, _target)
del _target, _mime


def target_to_mime(target: str) -> str:
    """Return the MIME type for an X11 selection target atom name.

    The lookup is case-sensitive: X11 atom names are compared byte-for-byte
    by the server, and ``utf8_string`` is a different atom from
    ``UTF8_STRING``. Accepting either case here would hide bugs in callers
    that build atom names from user input.

    :raises UnknownTargetError: if *target* is not a known atom name.
    """
    try:
        return TARGET_TO_MIME[target]
    except KeyError:
        raise UnknownTargetError(f"unknown X11 selection target: {target!r}") from None


def mime_to_target(mime: str) -> str:
    """Return the preferred X11 selection target atom name for a MIME type.

    Matching is exact and case-sensitive; MIME type names are case-insensitive
    per RFC 2045, but the charset parameter values are not, and we do not want
    to silently normalise one and not the other. Callers with loose input
    should normalise before calling.

    :raises UnknownMimeError: if *mime* is not a known MIME type.
    """
    try:
        return MIME_TO_TARGET[mime]
    except KeyError:
        raise UnknownMimeError(f"unknown MIME type: {mime!r}") from None
