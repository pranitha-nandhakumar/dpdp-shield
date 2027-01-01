"""Normalise text for matching while remembering where every character came from."""
import unicodedata

DASHES = set("‐‑‒–—−")


def normalize(text: str) -> tuple[str, list[int]]:
    """Return (normalised text, index_map); index_map[i] is the original code-point offset."""
    chars, index_map = [], []
    for i, ch in enumerate(text):
        category = unicodedata.category(ch)
        if category == "Cf":  # zero-width characters used to split identifiers
            continue
        if category == "Nd":  # Devanagari, fullwidth and other decimal digits
            ch = str(unicodedata.decimal(ch))
        elif ch in DASHES:
            ch = "-"
        elif category == "Zs":
            ch = " "
        elif "\uff01" <= ch <= "\uff5e":
            ch = chr(ord(ch) - 0xFEE0)
        chars.append(ch)
        index_map.append(i)
    return "".join(chars), index_map


def original_span(index_map: list[int], start: int, end: int) -> tuple[int, int]:
    return index_map[start], index_map[end - 1] + 1
