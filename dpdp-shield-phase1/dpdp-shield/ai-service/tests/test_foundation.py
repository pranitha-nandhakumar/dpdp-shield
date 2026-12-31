from fastapi.testclient import TestClient
from pydantic import BaseModel

from app.main import app


class Probe(BaseModel):
    number: int


@app.post("/_test/probe")
def probe(body: Probe):
    return body


client = TestClient(app)


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_validation_errors_do_not_echo_input():
    response = client.post("/_test/probe", json={"number": "seeded.person@example.com"})
    assert response.status_code == 422
    assert "seeded.person" not in response.text
