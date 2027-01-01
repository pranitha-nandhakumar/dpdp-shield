import re

from .base import PatternDetector


class PhoneDetector(PatternDetector):
    type = "PHONE"
    # Optional +91 / 91 / 0, then 10 digits (optionally 5+5). 5xxxxxxxxx is accepted for synthetic data.
    pattern = re.compile(r"(?<![0-9+])(?:\+91[ -]?|91[ -]|0)?[5-9]\d{4}[ -]?\d{5}(?![0-9])",
                         re.ASCII)

    def validate(self, value):
        return "valid" if re.sub(r"\D", "", value)[-10] in "6789" else "format_only"
