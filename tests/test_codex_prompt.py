"""Inspect the real Codex CLI's model request without making a model call."""
import base64
import json
import os
import shutil
import ssl
import subprocess
import threading
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

from house import codex_agent, model
from house.layout_format import parse_layout
from house.prompt import build_prompt
from house.run_100_rooms import (COST_TEMPLATE_PATH, REFACTOR_COST_TEMPLATE_PATH, REFACTOR_TEMPLATE_PATH,
                                 SIZE, TEMPLATE_PATH, Call, request, rooms_added)


MODEL = codex_agent.DEFAULT_MODEL
DUMMY_TOKEN = "localhost-capture-only"
HOUSE_1 = Path(__file__).resolve().parents[1] / "runs_100_rooms/seeds/house1.txt"


@pytest.fixture
def capture_server(tmp_path):
    openssl = shutil.which("openssl")
    if openssl is None:
        pytest.skip("OpenSSL is needed for the loopback HTTPS fixture")
    cert = tmp_path / "loopback-cert.pem"
    key = tmp_path / "loopback-key.pem"
    subprocess.run([
        openssl, "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "1",
        "-subj", "/CN=127.0.0.1", "-addext", "subjectAltName=IP:127.0.0.1",
        "-addext", "basicConstraints=critical,CA:FALSE", "-keyout", str(key), "-out", str(cert),
    ], check=True, capture_output=True, timeout=10)
    tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    tls.load_cert_chain(cert, key)
    requests = []
    routes = []

    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def do_GET(self):
            routes.append(self.path)
            if self.headers.get("Upgrade", "").lower() == "websocket":
                self.respond("application/json", b"{}", status=426)
                return
            if self.path == "/backend-api/wham/accounts/check":
                account = {"id": "capture-test",
                           "workspace_backend_origin": "https://127.0.0.1:%d" % self.server.server_port,
                           "account_routing_override": "NO_CONSTRAINT"}
                self.respond("application/json", json.dumps({"accounts": [account]}).encode())
                return
            self.respond("application/json", b'{"models":[]}')

        def do_POST(self):
            routes.append(self.path)
            if not self.path.split("?", 1)[0].endswith("/responses"):
                self.respond("application/json", b"{}")
                return
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            requests.append((self.headers.get("Authorization"), body))
            events = (
                {"type": "response.created", "response": {"id": "test-response"}},
                {"type": "response.output_item.done", "item": {
                    "id": "test-message", "type": "message", "role": "assistant", "status": "completed",
                    "content": [{"type": "output_text", "text": "canned reply", "annotations": []}],
                }},
                {"type": "response.completed", "response": {"id": "test-response", "status": "completed",
                 "usage": {"input_tokens": 40, "output_tokens": 7, "total_tokens": 47}}},
            )
            stream = "".join("data: " + json.dumps(event) + "\n\n" for event in events)
            self.respond("text/event-stream", stream.encode())

        def respond(self, content_type, body, status=200):
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Connection", "close")
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *_):
            pass

    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        server.socket = tls.wrap_socket(server.socket, server_side=True)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield "https://127.0.0.1:%d" % server.server_port, cert, requests, routes
        finally:
            server.shutdown()
            thread.join()


def codex_test_environment(tmp_path, cert):
    settings = tmp_path / "codex-state"
    settings.mkdir()
    claims = base64.urlsafe_b64encode(b'{"email":"capture@example.invalid"}').decode().rstrip("=")
    auth = {
        "auth_mode": "chatgpt",
        "tokens": {
            "id_token": "eyJhbGciOiJub25lIn0." + claims + ".fixture",
            "access_token": DUMMY_TOKEN,
            "refresh_token": DUMMY_TOKEN,
            "account_id": "capture-test",
        },
        "last_refresh": datetime.now(timezone.utc).isoformat(),
    }
    (settings / "auth.json").write_text(json.dumps(auth))
    # Give the child no real credentials and route non-loopback proxy traffic to a closed port.
    return {
        "PATH": os.environ["PATH"],
        "CODEX_HOME": str(settings),
        "CODEX_CA_CERTIFICATE": str(cert),
        "HTTP_PROXY": "http://127.0.0.1:1",
        "HTTPS_PROXY": "http://127.0.0.1:1",
        "ALL_PROXY": "http://127.0.0.1:1",
        "NO_PROXY": "127.0.0.1",
    }


@pytest.fixture
def house_prompt(template_path, call):
    previous_size = model.COLS
    model.set_grid_size(SIZE)
    try:
        seed = HOUSE_1.read_text()
        wanted = request(call, rooms_added(parse_layout(seed)))
        return build_prompt(seed, wanted, template=template_path.read_text().rstrip("\n"))
    finally:
        model.set_grid_size(previous_size)


@pytest.mark.parametrize(("model_id", "isolated", "template_path", "call"), [
    pytest.param(MODEL, False, TEMPLATE_PATH, Call("all", 0), id="control"),
    pytest.param(MODEL, True, TEMPLATE_PATH, Call("all", 0), id="prompt-only"),
    pytest.param("gpt-6.2-astra", True, REFACTOR_COST_TEMPLATE_PATH, Call("all", 0), id="astra-run4-all00"),
    pytest.param("gpt-6.2-astra", True, REFACTOR_COST_TEMPLATE_PATH, Call("step", 1), id="astra-run4-step01"),
    *[
        pytest.param("gpt-6.3-astra", True, template, call, id=f"astra63-run{run}-{call}")
        for run, template in (
            (1, TEMPLATE_PATH),
            (3, REFACTOR_TEMPLATE_PATH),
            (4, REFACTOR_COST_TEMPLATE_PATH),
            (5, COST_TEMPLATE_PATH),
        )
        for call in (Call("all", 0), Call("step", 1))
    ],
])
def test_codex_prompt_capture(tmp_path, capture_server, house_prompt, monkeypatch, model_id, isolated):
    if shutil.which("codex") is None:
        pytest.skip("Codex CLI is needed to capture its request")

    server, cert, requests, routes = capture_server
    env = codex_test_environment(tmp_path, cert)
    route = [
        "-c", "chatgpt_base_url=" + json.dumps(server + "/backend-api/"),
        "-c", 'cli_auth_credentials_store="file"',
        "--disable", "enable_request_compression",
    ]
    if isolated:
        real_command = codex_agent.codex_exec_command

        def local_command(selected_model, effort, catalog):
            return [*real_command(selected_model, effort, catalog), *route]

        monkeypatch.setattr(codex_agent, "codex_environment", lambda: env)
        monkeypatch.setattr(codex_agent, "codex_exec_command", local_command)
        monkeypatch.setattr(codex_agent, "TIMEOUT_SECONDS", 30)
        codex_agent.check_codex_chatgpt_login()
        reply = codex_agent.ask_codex(house_prompt, model_id, "medium")
        assert reply.text == "canned reply"
        assert reply.usage["output_tokens"] == 7
        assert reply.usage["cost_usd"] is None
    else:
        done = subprocess.run([
            "codex", "exec", "--ephemeral", "--skip-git-repo-check", "--ignore-user-config", "--json",
            "--model", model_id, "--sandbox", "read-only", "-c", 'model_reasoning_effort="medium"',
            "-c", 'forced_login_method="chatgpt"', "--disable", "apps", *route, "-",
        ], input=house_prompt, text=True, capture_output=True, cwd=tmp_path, env=env, timeout=30)
        assert done.returncode == 0, (routes, done.stderr, done.stdout[:1500])

    assert len(requests) == 1, routes
    authorization, body = requests[0]
    assert authorization == "Bearer " + DUMMY_TOKEN
    assert body["model"] == model_id
    assert body["reasoning"]["effort"] == "medium"
    user_message = {"type": "message", "role": "user", "content": [{"type": "input_text", "text": house_prompt}]}
    request_metadata = {"id", "internal_chat_message_metadata_passthrough"}
    messages = [{key: value for key, value in item.items() if key not in request_metadata}
                for item in body["input"]]
    if isolated:
        assert not body.get("instructions")
        assert not body.get("tools")
        assert messages == [user_message]
    else:
        matching = [item for item in messages if item.get("content") == user_message["content"]]
        assert matching == [user_message]
        assert any(item.get("role") == "developer" and item.get("content") for item in messages)


def test_codex_output_distinguishes_truncation_from_failed_authentication():
    def failed(message):
        return json.dumps({"type": "turn.failed", "error": {"message": message}})

    assert codex_agent.parse_codex_output(failed("max_output_tokens"), returncode=1).cut_off
    with pytest.raises(RuntimeError, match="ChatGPT login expired"):
        codex_agent.parse_codex_output(failed("ChatGPT login expired"), returncode=1)
