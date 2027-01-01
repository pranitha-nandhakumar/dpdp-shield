"""Orchestrates preprocessing, detectors, confidence, thresholds and overlap resolution."""
import json
import os
from dataclasses import dataclass
from pathlib import Path

from .detectors import experimental
from .detectors.aadhaar import AadhaarDetector
from .detectors.email import EmailDetector
from .detectors.pan import PanDetector
from .detectors.phone import PhoneDetector
from .detectors.upi import UpiDetector
from .preprocessing.normalize import normalize, original_span

MAX_CHARS = 8000
CALIBRATION_PATH = Path(__file__).with_name("calibration.json")
CORE = (AadhaarDetector(), PanDetector(), UpiDetector(), PhoneDetector(), EmailDetector())


class DetectionError(Exception):
    """Carries a fixed code only, never input text."""


@dataclass(frozen=True)
class Config:
    threshold: float = 0.5
    experimental: bool = False

    @classmethod
    def from_env(cls):
        threshold = float(os.getenv("DETECTION_THRESHOLD", "0.5"))
        if not 0 <= threshold <= 1:
            raise ValueError("invalid DETECTION_THRESHOLD")
        return cls(threshold, os.getenv("ENABLE_EXPERIMENTAL_ENTITIES", "false").lower() == "true")


def confidence(signature: str, table: dict) -> float:
    """Laplace-smoothed precision seen on training data, backing off to broader evidence."""
    kind, _, _, context = signature.split(":")
    for key in (signature, f"{kind}:{context}", f"*:{context}"):
        if key in table:
            tp, total = table[key]
            return (tp + 1) / (total + 2)
    return 0.5


class DetectionEngine:
    def __init__(self, config: Config = Config(), calibration: dict | None = None):
        if calibration is None:  # fail at start-up if the file is missing
            calibration = json.loads(CALIBRATION_PATH.read_text(encoding="utf-8"))["counts"]
        self.config, self.table = config, calibration
        self.detectors = CORE + ((experimental.NAME, experimental.ADDRESS) if config.experimental else ())

    def candidates(self, normalized: str):
        for detector in self.detectors:
            try:
                yield from detector.detect(normalized)
            except Exception:  # fail closed: never return a partial result
                raise DetectionError("DETECTOR_FAILED") from None

    def detect(self, text: str) -> list[dict]:
        if not isinstance(text, str):
            raise DetectionError("INVALID_TYPE")
        if len(text) > MAX_CHARS:
            raise DetectionError("TEXT_TOO_LONG")
        normalized, index_map = normalize(text)
        scored = []
        for c in self.candidates(normalized):
            score = 0.5 if c.validation == "unverified" else confidence(c.signature, self.table)
            # 12 solid digits failing the checksum, with no Aadhaar cue, are just a number.
            if c.signature == "AADHAAR:checksum_failed:solid:bare":
                continue
            if score >= self.config.threshold:
                scored.append((c, score))
        # Overlaps: the longer span wins (protects more text), then the higher confidence.
        scored.sort(key=lambda x: (x[0].start - x[0].end, -x[1], x[0].type))
        kept = []
        for c, score in scored:
            if all(c.end <= k.start or c.start >= k.end for k, _ in kept):
                kept.append((c, score))
        result = []
        for c, score in sorted(kept, key=lambda x: x[0].start):
            start, end = original_span(index_map, c.start, c.end)
            result.append({"type": c.type, "value": text[start:end], "start": start, "end": end,
                           "confidence": round(score, 3), "method": c.method, "validation": c.validation})
        return result
