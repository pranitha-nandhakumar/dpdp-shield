"""Estimate confidence from the TRAIN split only: python -m evaluation.calibrate"""
import json
from collections import defaultdict
from pathlib import Path

from app.engine import CALIBRATION_PATH, CORE
from app.preprocessing.normalize import normalize, original_span

TRAIN = Path(__file__).resolve().parents[2] / "datasets" / "train" / "train.jsonl"


def counts() -> dict:
    table = defaultdict(lambda: [0, 0])
    for line in TRAIN.read_text(encoding="utf-8").splitlines():
        sample = json.loads(line)
        gold = {(e["type"], e["start"], e["end"]) for e in sample["entities"]}
        text, index_map = normalize(sample["text"])
        for detector in CORE:
            for c in detector.detect(text):
                hit = (c.type, *original_span(index_map, c.start, c.end)) in gold
                kind, _, _, context = c.signature.split(":")
                for key in (c.signature, f"{kind}:{context}", f"*:{context}"):
                    table[key][0] += hit
                    table[key][1] += 1
    return dict(sorted(table.items()))


if __name__ == "__main__":
    CALIBRATION_PATH.write_text(json.dumps({"source": "train split v1.0.0", "counts": counts()}, indent=1) + "\n")
