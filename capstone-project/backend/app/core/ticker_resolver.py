"""
Maps user-provided company names and aliases to canonical ticker symbols.

Resolved companies are converted into ticker symbols for downstream tools.
Unknown companies are returned separately so they can be handled by
availability checks or external data providers.
"""

from rapidfuzz import process, fuzz


ALIASES = {
    "NVDA": ["nvda", "nvidia", "nvidia corp", "nvidia corporation"],
    "MSFT": ["msft", "microsoft", "microsoft corp", "microsoft corporation"],
    "AAPL": ["aapl", "apple", "apple inc", "apple inc."],
}

# Reverse lookup: normalized company alias -> canonical ticker.
_LOOKUP = {
    alias: ticker
    for ticker, aliases in ALIASES.items()
    for alias in aliases
}


def resolve_ticker(name: str) -> str | None:
    """Returns the canonical ticker for a company name or alias."""

    normalized = name.strip().lower()

    # Fast path: exact alias match.
    if normalized in _LOOKUP:
        return _LOOKUP[normalized]

    # Fallback: handle minor spelling mistakes without relying on the LLM.
    match = process.extractOne(normalized, _LOOKUP.keys(), scorer=fuzz.ratio)

    if match and match[1] >= 85:
        return _LOOKUP[match[0]]

    return None


def resolve_tickers(names: list[str]) -> tuple[list[str], list[str]]:
    """
    Resolves multiple company references into canonical tickers.

    Returns:
        resolved tickers
        unavailable companies
    """

    resolved = []
    unavailable = []

    for name in names:
        ticker = resolve_ticker(name)

        if ticker:
            resolved.append(ticker)
        else:
            unavailable.append(name)

    return resolved, unavailable
