"""Keep credentials and account identifiers out of log lines."""

from .consts import TO_REDACT

REDACTED = "**REDACTED**"


def redact(data):
    """Return a copy of data with every TO_REDACT key masked, at any depth."""
    if isinstance(data, dict):
        return {
            key: REDACTED if key in TO_REDACT and value is not None else redact(value)
            for key, value in data.items()
        }

    if isinstance(data, list):
        return [redact(item) for item in data]

    return data
