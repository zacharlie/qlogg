"""
Boolean utility functions
"""

def is_truthy(value: str | bool | int | None) -> bool:
    """Convert various value types to boolean"""
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        return value.lower() in ("true", "1", "yes", "on", "enabled")
    if isinstance(value, int):
        return value != 0
    return False
