"""Shared normalization for user-entered list searches."""

MAX_SEARCH_LENGTH = 120


def normalize_search_term(value):
    """Return a bounded, whitespace-trimmed search term."""
    return str(value or '').strip()[:MAX_SEARCH_LENGTH]


def contains_pattern(value):
    """Build a SQL LIKE contains-pattern where user wildcards are literal."""
    term = normalize_search_term(value)
    escaped = term.replace('\\', '\\\\').replace('%', '\\%').replace('_', '\\_')
    return '%' + escaped + '%'
