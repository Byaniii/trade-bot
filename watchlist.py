"""
watchlist.py — Load and validate watchlist symbols.

Supports:
  - Comma-separated symbols via CLI argument
  - A text file with one symbol per line
"""

from pathlib import Path


def load_watchlist(source: str) -> list[str]:
    """
    Load a list of PSE stock symbols.

    Parameters
    ----------
    source : str
        Either a comma-separated string of symbols (e.g. "JFC,BDO,SM")
        or a path to a text file with one symbol per line.

    Returns
    -------
    list[str]
        Uppercase, deduplicated list of symbols.
    """
    path = Path(source)

    if path.is_file():
        symbols = _load_from_file(path)
    else:
        symbols = _parse_csv_string(source)

    if not symbols:
        raise ValueError(f"No symbols found in: '{source}'")

    return symbols


def _load_from_file(path: Path) -> list[str]:
    """Read symbols from a text file (one per line, # comments ignored)."""
    symbols = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#"):
                symbols.append(line.upper())
    return list(dict.fromkeys(symbols))  # dedupe preserving order


def _parse_csv_string(text: str) -> list[str]:
    """Parse comma-separated symbols."""
    symbols = [s.strip().upper() for s in text.split(",") if s.strip()]
    return list(dict.fromkeys(symbols))
