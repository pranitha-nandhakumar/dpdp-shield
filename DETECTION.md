# Detection engine

## Pipeline
`text -> normalise (with offset map) -> detectors -> calibrated confidence -> threshold -> overlap resolution`

All code is in `ai-service/app/`. Nothing is stored or logged.

- **Normalisation** converts Devanagari and fullwidth digits, dash and space variants, and drops zero-width characters. Every output offset maps back to the original text, in code points.
- **Overlaps:** the longer span wins, then higher confidence.
- **Failure:** a detector error returns 503 and no partial result.

| Detector | Matches | Validation status |
|---|---|---|
| Aadhaar | 12 digits, solid or 4-4-4 | `valid` (Verhoeff), `checksum_failed`, `format_only` (starts 0/1). A checksum failure that is solid with no cue is ignored |
| PAN | 5 letters, 4 digits, 1 letter, any case | `valid` if 4th letter is a holder type |
| UPI | `name@handle` without a dot suffix | `valid` for known handles |
| Phone | 10 digits starting 5-9, optional +91/91/0 | `valid` for 6-9 |
| Email | `local@domain.tld` | `valid` (syntax only) |

**Context:** cue words (English, Hinglish, Devanagari) within 40 characters, or a reference word (order, invoice, SKU...) directly before the value.

**Confidence** is `(correct + 1) / (matches + 2)` for the same evidence on the train split, stored in `calibration.json`. It describes synthetic data only and is not a real-world probability. Rebuild with `python -m evaluation.calibrate` after changing a detector.

**NLP extension point:** any object with `detect(text)` yielding `Candidate` can be added. No model is bundled: there is no labelled name/address data to choose or judge one.

## Internal API
`POST /internal/detect`, header `X-Service-Secret`, body `{"text": "My PAN is ABCXD1234E"}` (1-8000 code points)
```json
{"entities":[{"type":"PAN","value":"ABCXD1234E","start":10,"end":20,"confidence":0.994,"method":"context","validation":"format_only"}]}
```
(Confidence is illustrative.) Errors: 401, 422, 503. `value` is for the trusted caller only; Express must drop it and rename `method` to `detector` to keep the public contract in `API_SPEC.md`.

## Settings
`AI_SERVICE_SECRET` (32+ characters), `DETECTION_THRESHOLD` (0.5), `ENABLE_EXPERIMENTAL_ENTITIES` (false).

## Evaluation
From `ai-service/`: `python -m evaluation.run --split validation|test [--save]`. Results are in `evaluation/results/`. Exact match requires type, start and end. False-positive rate is the share of PII-free samples with any detection.

All splits score 1.0. **This is not evidence of real-world accuracy.** The data is templated, values have uniform shapes, and one author wrote the templates and the detector, including those in test. Families are separated between splits, but vocabulary and style are shared. After the test run, one rule was added (unsupported solid 12 digits); it cannot affect the synthetic Aadhaar values, which start with 0 or 1.

## Known limitations
- Spelled-out numbers, "at/dot" obfuscation, spaces inside a PAN and 3-3-4 phone grouping are missed.
- A reference word directly before a value suppresses it, even if the sentence later says it is the person's number.
- Any 10-digit number starting 5-9 is treated as a phone, including ordinary quantities.
- A UPI handle followed by a hyphen is missed; `name@gmail` is labelled UPI.
- Only +91-style numbers. Tanglish and native-script Tamil are unsupported.
- NAME and ADDRESS are experimental, off by default and unmeasured. Address needs a cue word and PIN code.

## Names and addresses: proposed dataset extension
Keep v1 unchanged. Add `datasets/extensions/names-addresses-v1/` with its own train, validation and test splits by template family, synthetic names and non-existent addresses, hard negatives (brands, places, Hindi words that are also names) and a test set written by someone other than the detector author. Then compare the cue rules with a multilingual NER model on validation data.
