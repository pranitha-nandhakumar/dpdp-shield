"""Load, validate and summarise the dataset: python datasets/generator/dataset.py"""
import hashlib
import json
import re
import sys
from collections import Counter
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SPLITS = ("train", "validation", "test")
TYPES = {"AADHAAR", "PAN", "UPI_ID", "PHONE", "EMAIL"}
FIELDS = {"id": str, "text": str, "language": str, "category": str, "template_family": str,
          "entities": list, "entity_types": list, "expected_action": str, "synthetic": bool}


def load(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def check_rows(rows):
    """Schema, offsets, overlap and label consistency."""
    errors = []
    for x in rows:
        bad = [k for k, t in FIELDS.items() if not isinstance(x.get(k), t)]
        if bad or set(x) != set(FIELDS):
            errors.append(f"{x.get('id')}: schema {bad}")
            continue
        end = 0
        for e in sorted(x["entities"], key=lambda e: e["start"]):
            if e["type"] not in TYPES or x["text"][e["start"]:e["end"]] != e["value"] or not e["value"]:
                errors.append(f"{x['id']}: bad annotation")
            if e["start"] < end:
                errors.append(f"{x['id']}: overlap")
            end = e["end"]
        if x["entity_types"] != sorted({e["type"] for e in x["entities"]}):
            errors.append(f"{x['id']}: entity_types")
        if x["expected_action"] != ("mask" if x["entities"] else "allow") or x["synthetic"] is not True:
            errors.append(f"{x['id']}: action or synthetic flag")
        if x["category"] == "mixed" and len(x["entities"]) < 2:
            errors.append(f"{x['id']}: mixed needs 2+ entities")
        if x["category"] == "negative" and x["entities"]:
            errors.append(f"{x['id']}: negative has entities")
    return errors


def skeleton(x):
    """Text with PII and digits neutralised, to find same-sentence copies."""
    text = x["text"]
    for e in sorted(x["entities"], key=lambda e: -e["start"]):
        text = text[:e["start"]] + e["type"] + text[e["end"]:]
    return " ".join(re.sub(r"\d", "0", text.casefold()).split())


def duplicates(rows):
    counts = Counter(x["text"].casefold() for x in rows) + Counter()
    ids = Counter(x["id"] for x in rows)
    return sum(n - 1 for n in counts.values()) + sum(n - 1 for n in ids.values())


def leakage(data):
    keys = {"family": lambda x: {x["template_family"]}, "text": lambda x: {x["text"].casefold()},
            "skeleton": lambda x: {skeleton(x)},
            "value": lambda x: {re.sub(r"\W", "", e["value"].casefold()) for e in x["entities"]}}
    sets = {s: {k: set().union(*map(f, rows)) for k, f in keys.items()} for s, rows in data.items()}
    return {k: sum(len(sets[a][k] & sets[b][k]) for a, b in combinations(data, 2)) for k in keys}


def max_cross_split_similarity(data):
    """Highest character 4-gram Jaccard between family sentences in different splits."""
    def grams(s):
        return {s[i:i + 4] for i in range(len(s) - 3)}
    reps = {}
    for split, rows in data.items():
        for x in rows:
            reps.setdefault((split, x["template_family"]), grams(skeleton(x)))
    return max(len(a & b) / len(a | b) for (ka, a), (kb, b) in combinations(reps.items(), 2) if ka[0] != kb[0])


def stats(rows):
    return {"samples": len(rows),
            "families": len({x["template_family"] for x in rows}),
            "negative_samples": sum(not x["entities"] for x in rows),
            "categories": dict(sorted(Counter(x["category"] for x in rows).items())),
            "languages": dict(sorted(Counter(x["language"] for x in rows).items())),
            "entities": dict(sorted(Counter(e["type"] for x in rows for e in x["entities"]).items()))}


def validate(root=ROOT):
    data = {s: load(root / s / f"{s}.jsonl") for s in SPLITS}
    rows = [x for s in SPLITS for x in data[s]]
    meta = json.loads((root / "dataset_metadata.json").read_text(encoding="utf-8"))
    changed = [p for p, h in meta["sha256"].items() if hashlib.sha256((root / p).read_bytes()).hexdigest() != h]
    return {"errors": check_rows(rows + load(root / "challenge" / "tanglish.jsonl")),
            "duplicates": duplicates(rows), "leakage": leakage(data),
            "max_cross_split_similarity": round(max_cross_split_similarity(data), 3),
            "changed_files": changed, "total": stats(rows),
            "splits": {s: stats(data[s]) for s in SPLITS}}


if __name__ == "__main__":
    report = validate()
    print(json.dumps(report, indent=1))
    sys.exit(bool(report["errors"] or report["duplicates"] or any(report["leakage"].values())
                  or report["changed_files"]))
