"""Scoring only. `predictions` maps sample id -> [{type,start,end}]. No detector lives here."""


def overlaps(a, b):
    return a["start"] < b["end"] and b["start"] < a["end"]


def match(gold, pred, partial):
    used, hits = set(), []
    for g in gold:
        for i, p in enumerate(pred):
            same = overlaps(g, p) if partial else (g["start"], g["end"]) == (p["start"], p["end"])
            if i not in used and g["type"] == p["type"] and same:
                used.add(i)
                hits.append(g["type"])
                break
    return hits


def ratio(a, b):
    return a / b if b else None  # undefined is not zero


def scores(tp, fp, fn):
    return {"tp": tp, "fp": fp, "fn": fn, "precision": ratio(tp, tp + fp), "recall": ratio(tp, tp + fn),
            "f1": ratio(2 * tp, 2 * tp + fp + fn)}


def evaluate(samples, predictions, partial=False):
    missing = [s["id"] for s in samples if s["id"] not in predictions]
    if missing:
        raise ValueError(f"{len(missing)} samples have no prediction entry")
    totals, by_type, by_lang, clean, flagged = [0, 0, 0], {}, {}, 0, 0
    for s in samples:
        gold, pred = s["entities"], predictions[s["id"]]
        hits = match(gold, pred, partial)
        lang = by_lang.setdefault(s["language"], [0, 0, 0])
        for t in {e["type"] for e in gold + pred}:
            tp = hits.count(t)
            counts = (tp, sum(p["type"] == t for p in pred) - tp, sum(g["type"] == t for g in gold) - tp)
            for bucket in (totals, lang, by_type.setdefault(t, [0, 0, 0])):
                for i in range(3):
                    bucket[i] += counts[i]
        if not gold:
            clean += 1
            flagged += bool(pred)
    return {"match": "partial" if partial else "exact", "sample_count": len(samples),
            "overall": scores(*totals), "false_positive_rate": ratio(flagged, clean),
            "by_type": {k: scores(*v) for k, v in sorted(by_type.items())},
            "by_language": {k: scores(*v) for k, v in sorted(by_lang.items())}}
