"""Cue-based NAME and ADDRESS detection. Off by default: there is no labelled data to measure it."""
import re

from .base import Candidate


class CueDetector:
    def __init__(self, entity_type: str, pattern: str):
        self.type, self.pattern = entity_type, re.compile(pattern)

    def detect(self, text):
        for m in self.pattern.finditer(text):
            yield Candidate(self.type, m.start(1), m.end(1), "context", "unverified",
                            f"{self.type}:unverified:-:cue")


NAME = CueDetector("NAME", r"(?:(?i:my name is|mera naam|name:)|मेरा नाम)[ ]{1,3}"
                           r"((?!(?:hai|h)\b)(?:[A-Z][a-z]{1,30}|[\u0900-\u0963]{2,30})"
                           r"(?:[ ](?:[A-Z][a-z]{1,30})){0,2})")
# Requires a cue word and a 6-digit PIN code, so partial addresses are missed.
ADDRESS = CueDetector("ADDRESS", r"(?:(?i:address|pata)(?![A-Za-z])|पता)[ ]{0,3}(?:(?i:is|hai)[ ]|:|है[ ])?[ ]{0,3}"
                                 r"([^\n:?]{5,120}?(?<!\d)[1-9]\d{2}[ ]?\d{3}(?!\d))")
