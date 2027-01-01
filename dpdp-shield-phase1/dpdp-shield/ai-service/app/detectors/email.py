import re

from .base import PatternDetector


class EmailDetector(PatternDetector):
    type = "EMAIL"
    pattern = re.compile(r"(?<![A-Za-z0-9._%+-])[A-Za-z0-9._%+-]{1,64}@(?:[A-Za-z0-9-]{1,63}\.){1,8}"
                         r"[A-Za-z]{2,24}(?![A-Za-z0-9-])", re.ASCII)

    def validate(self, value):
        return "valid"
