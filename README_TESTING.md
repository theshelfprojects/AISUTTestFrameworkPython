Python AI SUT Test Framework

Overview

This tiny framework demonstrates how to write tests for an AI system-under-test (SUT).
It includes a simple `AIModel` interface, a deterministic `MockAIModel`, token-level
F1 and exact-match evaluators, and a pytest-based test suite.

Files created

- `ai_model.py`: Abstract model interface.
- `mock_model.py`: Deterministic mock implementation for tests.
- `http_model.py`: HTTP-backed adapter implementing `AIModel` (see examples below).
- `evaluators.py`: `exact_match` and `f1_score` utilities.
- `runner.py`: Tiny CLI wrapper to run pytest.
- `tests/test_integration.py`: Example tests covering edge cases.
- `tests/test_http_model.py`: Tests for the HTTP adapter (uses pytest monkeypatch to mock requests).
- `tests/test_http_integration.py`: Local Flask-based integration test.
- `pytest.ini`: Pytest configuration.
- `requirements.txt`: Minimal testing dependencies.

Setup (Windows PowerShell)

1. Create and activate a virtual environment (optional but recommended):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Run the tests

- Run via runner wrapper (from framework dir):

```powershell
python runner.py
```

- Or directly with pytest (useful for extra args):

```powershell
pytest -q
```

- Run a single test:

```powershell
pytest tests/test_http_model.py::test_post_json_response -q
```

HTTP adapter (`HTTPAIModel`) — quick examples

- POST example (default):

```python
from http_model import HTTPAIModel
m = HTTPAIModel(
    "https://api.example.com/generate",
    method="POST",
    headers={"Authorization": "Bearer <TOKEN>"},
    payload_key="prompt",
    response_key="text",
    timeout=10.0,
)
out = m.generate("Say hello")
print(out)
```

- GET example:

```python
from http_model import HTTPAIModel
m = HTTPAIModel("https://api.example.com/generate", method="GET", payload_key="q")
out = m.generate("What is the weather?")
print(out)
```

Auth examples

- Bearer token (constructor helper):

```python
m = HTTPAIModel("https://api.example.com/generate", bearer_token="MY_TOKEN")
# Authorization: Bearer MY_TOKEN header will be added automatically
```

- Basic auth (username/password):

```python
m = HTTPAIModel("https://api.example.com/generate", basic_auth=("user", "pass"))
# requests will send HTTP Basic Auth for the request
```

Notes on `HTTPAIModel` behavior

- For POST requests the prompt is sent as JSON `{payload_key: prompt}`.
- For GET requests the prompt is sent as a query parameter named `payload_key`.
- The adapter attempts to parse JSON and extract `response_key` if provided; otherwise
  it looks for common keys: `text`, `output`, `result`, `response`, `generated_text`.
- If the response is non-JSON it returns the raw response text.
- Network/HTTP errors are raised as `RuntimeError`.

Integration test details

- The repository includes `tests/test_http_integration.py` that spins up a tiny
  Flask app on port 5051 and verifies both POST and GET behavior end-to-end using
  `HTTPAIModel`.
- Make sure port 5051 is available when running tests locally. If the port is in
  use on your machine, change the port in the test before running.

Continuous integration (GitHub Actions)

A CI workflow was added at `.github/workflows/ci.yml`. The workflow runs pytest on
Ubuntu runners for Python 3.10 and 3.11 on push and pull requests that change files
under `PythonAISUTTestFramework/`.

If you push this repository to GitHub the workflow will run automatically. The CI job:
- Checks out code
- Installs Python
- Installs dependencies from `requirements.txt`
- Runs `pytest -q`

Extending the framework

- To test a real model, implement `AIModel` in a new adapter (e.g. `http_model.py`) — already provided.
- Add more evaluators (BLEU, ROUGE, exact substring match) under `evaluators.py`.
- Add performance/integration tests that spin up a local mock HTTP server (Flask/FastAPI) and run end-to-end tests.

Common issues & troubleshooting

- If pytest or requests are not found, ensure the virtual environment is activated and `requirements.txt` installed.
- Tests use package-relative imports and assume you run tests from the `PythonAISUTTestFramework` directory or have that directory on `PYTHONPATH`.
- If GitHub Actions CI fails, check the workflow logs; it runs the same pytest commands as described above.

Contact / Next steps

Tell me if you want any of the following added:
- A small local test server (Flask or FastAPI) and an end-to-end example test that calls it. (Already included)
- Additional evaluation metrics (ROUGE/BLEU) and demo tests. (Already included)
- An example adapter for a specific vendor API (I can add a safe template without secrets).
