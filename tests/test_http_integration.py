import threading
import time

from ..http_model import HTTPAIModel


# Simple Flask app factory used inside the test to avoid top-level import problems

def _create_app():
    from flask import Flask, request, jsonify

    app = Flask(__name__)

    @app.route("/generate", methods=["POST", "GET"])
    def generate():
        if request.method == "POST":
            data = request.get_json() or {}
            prompt = data.get("prompt", "")
        else:
            prompt = request.args.get("prompt", "")
        return jsonify({"text": f"ECHO: {prompt}"})

    return app


def _run_server(app, port):
    # Running Flask's built-in server in a thread is fine for local tests
    app.run(port=port, debug=False)


def test_http_model_end_to_end():
    # Import requests and Flask locally so tests don't fail static analysis when packages are missing
    import requests

    app = _create_app()

    # start flask server in background thread
    port = 5051
    t = threading.Thread(target=_run_server, args=(app, port), daemon=True)
    t.start()
    # give server a moment to start
    time.sleep(1)

    m = HTTPAIModel(f"http://127.0.0.1:{port}/generate", method="POST")
    out = m.generate("hello world", timeout=2.0)
    assert out == "ECHO: hello world"

    # test GET path
    m2 = HTTPAIModel(f"http://127.0.0.1:{port}/generate", method="GET")
    out2 = m2.generate("get prompt")
    assert out2 == "ECHO: get prompt"

    # server runs in daemon thread and will exit when tests finish
