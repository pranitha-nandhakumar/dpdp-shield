"""python -m evaluation.run --split validation  (error examples are never shown for test)"""
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

from app.engine import Config, DetectionEngine
from evaluation.metrics import evaluate

DATA = Path(__file__).resolve().parents[2] / "datasets"


def run(split: str, threshold: float = 0.5):
    path = DATA / split / f"{split}.jsonl"
    samples = [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines()]
    engine = DetectionEngine(Config(threshold=threshold))
    predictions = {s["id"]: engine.detect(s["text"]) for s in samples}
    report = {"split": split, "threshold": threshold, "dataset_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
              "exact": evaluate(samples, predictions), "partial": evaluate(samples, predictions, partial=True)}
    errors = Counter()
    for s in samples:
        gold = {(e["type"], e["start"], e["end"]) for e in s["entities"]}
        pred = {(e["type"], e["start"], e["end"]) for e in predictions[s["id"]]}
        for kind, items in (("FN", gold - pred), ("FP", pred - gold)):
            for item in items:
                errors[f"{kind} {item[0]} {s['template_family']}"] += 1
    return report, errors


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", choices=["train", "validation", "test"], default="validation")
    parser.add_argument("--save", action="store_true")
    args = parser.parse_args()
    report, errors = run(args.split)
    print(json.dumps(report, indent=1))
    if args.split != "test":
        print("errors by family:", dict(errors.most_common()))
    if args.save:
        out = Path(__file__).parent / "results"
        out.mkdir(exist_ok=True)
        (out / f"{args.split}.json").write_text(json.dumps(report, indent=1) + "\n")
