import re

from .base import PatternDetector

KNOWN_HANDLES = {"upi", "ybl", "ibl", "axl", "paytm", "apl", "okaxis", "okhdfcbank", "okicici", "oksbi"}


class UpiDetector(PatternDetector):
    type = "UPI_ID"
    # name@handle with no dot-suffix, which is what separates it from email.
    pattern = re.compile(r"(?<![A-Za-z0-9._-])[A-Za-z0-9][A-Za-z0-9._-]{1,63}@[A-Za-z][A-Za-z0-9]{1,31}"
                         r"(?![A-Za-z0-9_@-]|\.[A-Za-z0-9])", re.ASCII)

    def validate(self, value):
        return "valid" if value.rsplit("@", 1)[1].lower() in KNOWN_HANDLES else "format_only"
