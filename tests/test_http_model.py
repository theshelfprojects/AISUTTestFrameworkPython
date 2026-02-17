import pytest
import requests

from ..http_model import HTTPAIModel


class DummyResp:
    def __init__(self, json_data=None, text_data="", status_ok=True):
        self._json = json_data
        self.text = text_data
        self._status_ok = status_ok

    def json(self):
        if isinstance(self._json, Exception):
            raise self._json
        return self._json

    def raise_for_status(self):
        if not self._status_ok:
            raise requests.exceptions.HTTPError("status not ok")


def test_post_json_response(monkeypatch):
    def fake_post(url, json, headers, timeout):
        assert json.get("prompt") == "hello"
        return DummyResp(json_data={"text": "hi"}, text_data="hi")

    monkeypatch.setattr("requests.post", fake_post)

    m = HTTPAIModel("http://example.test/generate", method="POST")
    out = m.generate("hello")
    assert out == "hi"


def test_get_nonjson_response(monkeypatch):
    def fake_get(url, params, headers, timeout):
        return DummyResp(json_data=ValueError("not json"), text_data="raw text")

    monkeypatch.setattr("requests.get", fake_get)

    m = HTTPAIModel("http://example.test/generate", method="GET", payload_key="q")
    out = m.generate("abc")
    assert out == "raw text"


def test_post_request_exception(monkeypatch):
    def fake_post(url, json, headers, timeout):
        raise requests.exceptions.Timeout("timed out")

    monkeypatch.setattr("requests.post", fake_post)

    m = HTTPAIModel("http://example.test/generate", method="POST")
    with pytest.raises(RuntimeError):
        m.generate("hello")

