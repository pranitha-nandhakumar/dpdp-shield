"""Deterministic generator: python datasets/generator/generate.py"""
import hashlib
import json
import random
import re
import string
from pathlib import Path

from templates import T, TANGLISH

SEED = 20261231
ROOT = Path(__file__).resolve().parent.parent
QUOTA = {"aadhaar": 170, "pan": 170, "upi": 170, "phone": 170, "email": 170,
         "mixed": 250, "negative": 250, "ambiguous": 150}
SHARE = {"train": 0.6, "validation": 0.2, "test": 0.2}
LANG = {"en": "english", "hi": "hinglish", "inf": "informal_hinglish", "mx": "mixed", "dv": "devanagari"}
TYPES = {"A": "AADHAAR", "P": "PAN", "U": "UPI_ID", "F": "PHONE", "M": "EMAIL"}
SLOT = re.compile(r"\{([APUFMONC])(!?)\}")
PRE = {"en": ["", "Hi, ", "Hello team, ", "Quick one: ", "FYI ", "Note: "],
       "hi": ["", "Suno, ", "Namaste, ", "Ek kaam tha. ", "Sir, ", "Dekho, "],
       "inf": ["", "oye ", "bro ", "acha sun, ", "hello ji ", "arre "],
       "mx": ["", "Hi जी, ", "Listen, ", "एक बात: ", "Team, ", "Actually "],
       "dv": ["", "नमस्ते, ", "महोदय, ", "सुनिए, ", "जी, ", "ज़रूरी: "]}
POST = {"en": ["", " Thanks.", " This is urgent.", " 🙏", " Please help.", " Reply soon."],
        "hi": ["", " Dhanyavaad.", " Jaldi batana.", " 🙏", " Please help karo.", " Theek hai?"],
        "inf": ["", " plz", " 😅", " jldi", " ok?", " 👍"],
        "mx": ["", " Thank you जी.", " ASAP please.", " 🙏", " समझे?", " Jaldi करो."],
        "dv": ["", " धन्यवाद।", " कृपया जल्दी करें।", " 🙏", " मदद कीजिए।", " ठीक है?"]}
SPELLING = {"hai": "h", "please": "plz", "nahi": "nhi", "kar": "kr", "par": "pr", "bhai": "bhaii"}
DEVA = str.maketrans("0123456789", "०१२३४५६७८९")


def digits(r, n):
    return "".join(r.choice(string.digits) for _ in range(n))


def value(kind, r, lang):
    """Artificial values that cannot be real identifiers (see README)."""
    if kind in "AO":  # real Aadhaar numbers never start with 0 or 1
        d = r.choice("01") + digits(r, 11)
        v = r.choice(["{} {} {}", "{}-{}-{}", "{}{}{}"]).format(d[:4], d[4:8], d[8:])
        return v.translate(DEVA) if lang == "dv" and kind == "A" and r.random() < 0.25 else v
    if kind in "PC":  # 4th letter X/Z/Q is not a PAN holder type
        v = ("".join(r.choice(string.ascii_uppercase) for _ in range(3)) + r.choice("XZQ")
             + r.choice(string.ascii_uppercase) + digits(r, 4) + r.choice(string.ascii_uppercase))
        return v.lower() if kind == "P" and r.random() < 0.15 else v
    if kind in "FN":  # Indian mobile numbers do not start with 5
        d = "5" + digits(r, 9)
        return r.choice([d, d, f"{d[:5]} {d[5:]}", f"+91 {d}", f"+91-{d[:5]}-{d[5:]}", f"0{d}"])
    user = r.choice(["test", "demo", "mock", "sample", "fake", "dummy"]) + r.choice([".", "_", "", "-"]) \
        + r.choice(["user", "kumar", "devi", "shop", "rider", "tutor"]) + digits(r, r.randint(2, 4))
    if kind == "U":
        return f"{user}@{r.choice(['fakebank', 'testpay', 'mockupi', 'demobank'])}"
    host = r.choice(["example.com", "example.org", "example.net", "mail.example.co.in", "corp.test"])
    return f"{user}@{host}"


def respell(text, r):
    return re.sub(r"\b(hai|please|nahi|kar|par|bhai)\b",
                  lambda m: SPELLING[m[0]] if r.random() < 0.5 else m[0], text)


def render(template, lang, r):
    noisy = lang in ("hi", "inf") and r.random() < 0.3
    text, entities, last = r.choice(PRE.get(lang, [""])), [], 0
    for m in SLOT.finditer(template):
        literal = template[last:m.start()]
        text += respell(literal, r) if noisy else literal
        v = value(m[1], r, lang)
        if not m[2] and m[1] in TYPES:
            entities.append({"type": TYPES[m[1]], "value": v, "start": len(text), "end": len(text) + len(v)})
        text, last = text + v, m.end()
    tail = template[last:]
    text += (respell(tail, r) if noisy else tail) + r.choice(POST.get(lang, [""]))
    return text, entities


def record(sample_id, family, category, lang, text, entities):
    return {"id": sample_id, "text": text, "language": lang, "category": category,
            "template_family": family, "entities": entities,
            "entity_types": sorted({e["type"] for e in entities}),
            "expected_action": "mask" if entities else "allow", "synthetic": True}


def split_families(r):
    """Whole families go to one split; every split gets every category and language."""
    plan = {s: {} for s in SHARE}
    for category, by_lang in T.items():
        for lang, templates in by_lang.items():
            order = list(range(len(templates)))
            r.shuffle(order)
            held = max(1, round(len(order) * 0.2))
            for pos, i in enumerate(order):
                split = "test" if pos < held else "validation" if pos < 2 * held else "train"
                plan[split].setdefault(category, []).append(
                    (f"{category}-{lang}-{i + 1:02d}", lang, templates[i]))
    return plan


def build():
    r = random.Random(SEED)
    plan, seen, out, count = split_families(r), set(), {}, 0
    for split, share in SHARE.items():
        rows = []
        for category, families in plan[split].items():
            r.shuffle(families)
            for n in range(round(QUOTA[category] * share)):
                family, lang, template = families[n % len(families)]
                for _ in range(500):
                    text, entities = render(template, lang, r)
                    values = {re.sub(r"\W", "", e["value"].lower()) for e in entities}
                    if text.casefold() not in seen and not values & seen:
                        break
                else:
                    raise RuntimeError(f"cannot make a unique sample for {family}")
                seen |= values | {text.casefold()}
                count += 1
                rows.append(record(f"syn-{count:05d}", family, category, LANG[lang], text, entities))
        r.shuffle(rows)
        out[split] = rows
    out["challenge"] = [record(f"tng-{i:03d}", f"tanglish-{i}", "challenge", "tanglish", *render(t, "tg", r))
                        for i, t in enumerate(TANGLISH, 1)]
    return out


def dump(rows):
    return "".join(json.dumps(x, ensure_ascii=False) + "\n" for x in rows)


def main():
    from dataset import stats
    out, files = build(), {}
    for split, rows in out.items():
        name = "tanglish.jsonl" if split == "challenge" else f"{split}.jsonl"
        path = ROOT / split / name
        path.parent.mkdir(exist_ok=True)
        path.write_text(dump(rows), encoding="utf-8")
        files[f"{split}/{name}"] = hashlib.sha256(path.read_bytes()).hexdigest()
    meta = {"version": "1.0.0", "seed": SEED, "synthetic": True, "offsets": "unicode_code_points",
            "sha256": files, "stats": {s: stats(out[s]) for s in SHARE}}
    (ROOT / "dataset_metadata.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
