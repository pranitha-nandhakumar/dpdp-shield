# DPDP Shield synthetic dataset v1.0.0
Every record is artificial (`synthetic: true`). Seed 20261231; offsets are Unicode code points, `end` exclusive.

    python datasets/generator/generate.py   # rebuild
    python datasets/generator/dataset.py    # validate and print statistics

## Record
`id, text, language, category, template_family, entities[{type,value,start,end}], entity_types, expected_action (mask|allow), synthetic`

## Artificial values
| Type | Why it cannot be a real identifier |
|---|---|
| Aadhaar | starts with 0 or 1 |
| PAN | 4th letter is X, Z or Q |
| Phone | starts with 5 |
| Email | reserved `example.*` / `.test` domains, including `mail.example.co.in` |
| UPI | invented handles (`@fakebank`, `@testpay`, `@mockupi`, `@demobank`) |

The detector must therefore match by shape and context, not reject these as invalid, and must not depend on a list of real UPI handles.

## Labelling rule
A value offered as a person's identifier is annotated. The same shape named as something else (order, invoice, product code) is not. Bare values with an identifier's shape are annotated.

## Splits
Whole template families go to one split (60/20/20 by samples). Use train and validation for tuning. Do not inspect or tune against `test/`; its hash is recorded in `dataset_metadata.json`.
`challenge/tanglish.jsonl` is Tamil-English, outside v1 scope and excluded from all counts.
