"""
URL helper methods and logic.

This module provides utility functions for URL handling and parsing request parameters.
"""

import re
from typing import List


def parse_array_param(param: str | None) -> List[str]:
    """Parse comma/semicolon separated field parameter value into a list of strings.
    Handles both regular and URL-encoded values (e.g., %2C for comma, %3B for semicolon).
    Args:
        param (str | None): The input string parameter to parse.
    Returns:
        List[str]: A list of trimmed strings parsed from the input.
    """
    if not param:
        return []
    return [s.strip() for s in re.split(";|,|%3B|%2C", param) if s.strip()]
