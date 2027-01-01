import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Candidate:
    type: str
    start: int
    end: int
    method: str       # "regex" or "context" (a future model would use "nlp")
    validation: str   # "valid", "format_only", "checksum_failed" or "unverified"
    signature: str    # evidence key used to look up calibrated confidence


class PatternDetector:
    """Subclasses set `type` and `pattern` and may override validate() and shape()."""
    type: str
    pattern: re.Pattern

    def validate(self, value: str) -> str:
        return "format_only"

    def shape(self, value: str) -> str:
        return "-"

    def detect(self, text: str):
        from .context import evidence
        for m in self.pattern.finditer(text):
            status = self.validate(m[0])
            context = evidence(text, m.start(), m.end(), self.type)
            method = "context" if context == "cue" else "regex"
            yield Candidate(self.type, m.start(), m.end(), method, status,
                            f"{self.type}:{status}:{self.shape(m[0])}:{context}")
