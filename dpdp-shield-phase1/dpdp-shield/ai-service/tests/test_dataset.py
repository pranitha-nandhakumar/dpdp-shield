import sys
from pathlib import Path

from evaluation.metrics import evaluate

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "datasets" / "generator"))
import dataset  # noqa: E402
import generate  # noqa: E402


def test_committed_dataset_is_valid_and_split_60_20_20():
    report = dataset.validate()
    assert report["errors"] == [] and report["duplicates"] == 0 and report["changed_files"] == []
    assert set(report["leakage"].values()) == {0}
    assert [report["splits"][s]["samples"] for s in dataset.SPLITS] == [900, 300, 300]


def test_generation_is_reproducible():
    built = generate.build()
    for split in dataset.SPLITS:
        path = dataset.ROOT / split / f"{split}.jsonl"
        assert path.read_text(encoding="utf-8") == generate.dump(built[split])


def test_checks_catch_bad_data():
    row = generate.record("a", "f", "pan", "english", "x ABCXD1234E", [
        {"type": "PAN", "value": "ABCXD1234E", "start": 1, "end": 11}])
    assert dataset.check_rows([row])
    assert dataset.duplicates([row, row]) == 2
    assert dataset.leakage({"train": [row], "test": [row]})["family"] == 1


def test_metrics_on_hand_made_predictions():
    span = {"type": "PHONE", "start": 0, "end": 10}
    samples = [{"id": "1", "language": "english", "entities": [span]},
               {"id": "2", "language": "english", "entities": []}]
    preds = {"1": [{**span, "end": 8}], "2": [span]}
    exact = evaluate(samples, preds)
    assert (exact["overall"]["tp"], exact["overall"]["fp"], exact["overall"]["fn"]) == (0, 2, 1)
    assert exact["false_positive_rate"] == 1.0
    assert evaluate(samples, preds, partial=True)["overall"]["recall"] == 1.0
