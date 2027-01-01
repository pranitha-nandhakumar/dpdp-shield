import json
import time

import pytest
from fastapi.testclient import TestClient

from app import main
from app.detectors.aadhaar import verhoeff_ok
from app.engine import Config, DetectionEngine, DetectionError
from evaluation import calibrate
from evaluation.run import run

engine = DetectionEngine()
SECRET = "s" * 40


def found(text, eng=engine):
    result = eng.detect(text)
    for e in result:
        assert text[e["start"]:e["end"]] == e["value"]
    return [(e["type"], e["value"]) for e in result]


@pytest.mark.parametrize("text,kind,value", [
    ("My Aadhaar is 0123 4567 8901.", "AADHAAR", "0123 4567 8901"),
    ("aadhar no 1234-5678-9012 h", "AADHAAR", "1234-5678-9012"),
    ("My PAN is abcxd1234e", "PAN", "abcxd1234e"),
    ("Pay demo_user12@fakebank.", "UPI_ID", "demo_user12@fakebank"),
    ("call 55500 12345 pe", "PHONE", "55500 12345"),
    ("फ़ोन +91-55500-12345 है", "PHONE", "+91-55500-12345"),
    ("mail demo5550012345@example.com", "EMAIL", "demo5550012345@example.com"),
    ("मेरा आधार ०१२३ ४५६७ ८९०१ है", "AADHAAR", "०१२३ ४५६७ ८९०१"),
])
def test_detects(text, kind, value):
    assert found(text) == [(kind, value)]


@pytest.mark.parametrize("text", [
    "no.5550012345", "mob_5550012345", "pan-ABCXD1234E", "id_ABCXD1234E", "Aadhaar012345678901",
    "uid no.0123.4567.8901",
])
def test_identifiers_glued_to_punctuation(text):
    assert len(found(text)) == 1


@pytest.mark.parametrize("text", [
    "", "Aadhaar 0123 456 8901", "Aadhaar 01234567890123", "aadhaar 0123-4567 8901",
    "PAN ABCD1234E", "PAN ABCXD12345", "follow @demo_user", "call 12345 67890",
    "Order 012345678901 is late", "Tracking code 5550012345", "SKU ABCXD1234E",
    "XXXX XXXX 4821 is my masked Aadhaar",
])
def test_ignores(text):
    assert found(text) == []


def test_multiple_entities_and_unicode_offsets():
    text = "🙏 ज़रूरी: PAN ABCXD1234E, mail a.b@example.org, फोन ५५५००१२३४५"
    assert [k for k, _ in found(text)] == ["PAN", "EMAIL", "PHONE"]


def test_zero_width_and_fullwidth_keep_original_offsets():
    text = "PAN ABC\u200bXD1234E and ５５５００１２３４５"
    assert found(text) == [("PAN", "ABC\u200bXD1234E"), ("PHONE", "５５５００１２３４５")]


def test_overlap_keeps_the_longer_span():
    assert found("demo+5550012345@example.com") == [("EMAIL", "demo+5550012345@example.com")]


def test_checksum_status():
    assert verhoeff_ok("2363") and not verhoeff_ok("2364")
    number = next(f"23412341234{d}" for d in range(10) if verhoeff_ok(f"23412341234{d}"))
    assert engine.detect(f"Aadhaar {number}")[0]["validation"] == "valid"
    wrong = number[:-1] + str((int(number[-1]) + 1) % 10)
    assert engine.detect(f"Aadhaar {wrong}")[0]["validation"] == "checksum_failed"


def test_plain_twelve_digits_need_evidence():
    stem = "23412341234"
    good = next(stem + str(d) for d in range(10) if verhoeff_ok(stem + str(d)))
    bad = stem + str((int(good[-1]) + 1) % 10)
    assert found(bad) == []
    assert found(good) == [("AADHAAR", good)]
    assert found(f"aadhaar {bad}") == [("AADHAAR", bad)]


def test_threshold_is_configurable():
    assert found("Order 012345678901", DetectionEngine(Config(threshold=0.0)))


def test_experimental_entities_are_opt_in():
    text = "मेरा नाम डेमो है। Address: 12 Test Street, Demo Nagar 000000, pata: 4 Mock Road 999 999"
    assert found(text) == []
    kinds = [k for k, _ in found(text, DetectionEngine(Config(experimental=True)))]
    assert kinds == ["NAME", "ADDRESS"]


@pytest.mark.parametrize("bad", [None, 5, b"x", "x" * 8001])
def test_invalid_input(bad):
    with pytest.raises(DetectionError) as error:
        engine.detect(bad)
    assert "xxx" not in str(error.value)


def test_adversarial_input_finishes_quickly():
    started = time.perf_counter()
    for text in ("a" * 8000, "a." * 4000, "1 " * 4000, "a@" + "b." * 3999, "address " * 1000):
        DetectionEngine(Config(experimental=True)).detect(text)
    assert time.perf_counter() - started < 3


def test_calibration_file_matches_train_split():
    assert calibrate.counts() == engine.table


def test_validation_quality_gate():
    report, _ = run("validation")
    assert report["exact"]["overall"]["recall"] >= 0.97
    assert report["exact"]["false_positive_rate"] <= 0.05


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("AI_SERVICE_SECRET", SECRET)
    return TestClient(main.app)


def post(client, body, secret=SECRET):
    return client.post("/internal/detect", json=body, headers={"X-Service-Secret": secret})


def test_api(client, capsys, caplog):
    response = post(client, {"text": "PAN ABCXD1234E"})
    assert response.status_code == 200
    assert set(response.json()["entities"][0]) == {
        "type", "value", "start", "end", "confidence", "method", "validation"}
    assert "ABCXD1234E" not in capsys.readouterr().out + caplog.text


def test_api_rejects_without_echoing(client):
    seed = "ABCXD1234E"
    assert post(client, {"text": seed}, "wrong").status_code == 401
    for body in ({"text": ""}, {"text": 5}, {"text": seed * 900}, {"text": "a", "extra": seed}):
        response = post(client, body)
        assert response.status_code == 422 and seed not in response.text


def test_api_closed_without_secret(client, monkeypatch):
    monkeypatch.delenv("AI_SERVICE_SECRET")
    assert post(client, {"text": "x"}, "").status_code == 401


def test_detector_failure_fails_closed(client, monkeypatch):
    class Broken:
        def detect(self, text):
            raise RuntimeError(text)
    monkeypatch.setattr(main.engine, "detectors", (Broken(),))
    response = post(client, {"text": "ABCXD1234E"})
    assert response.status_code == 503 and "ABCXD" not in response.text
