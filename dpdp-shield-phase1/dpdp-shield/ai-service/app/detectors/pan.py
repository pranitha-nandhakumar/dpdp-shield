import re

from .base import PatternDetector


class PanDetector(PatternDetector):
    type = "PAN"
    pattern = re.compile(r"(?<![A-Za-z0-9])[A-Za-z]{5}\d{4}[A-Za-z](?![A-Za-z0-9])", re.ASCII)

    def validate(self, value):  # 4th letter encodes the holder type
        return "valid" if value[3].upper() in "PCHFATBLJG" else "format_only"
