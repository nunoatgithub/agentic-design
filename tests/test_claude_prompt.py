"""Inspect the real Claude Code CLI's model request without making a model call."""
import json
import os
import shutil
import ssl
import subprocess
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

from house import model, run_agents
from house.layout_format import parse_layout
from house.prompt import build_prompt
from house.run_100_rooms import (COST_TEMPLATE_PATH, REFACTOR_COST_TEMPLATE_PATH, REFACTOR_TEMPLATE_PATH,
                                 SIZE, TEMPLATE_PATH, Call, make_call, outcome, request, rooms_added)


DUMMY_TOKEN = "localhost-capture-only"
EMAIL = "capture@example.invalid"
API_HOST = "api.anthropic.com"
ACCOUNT = "11111111-1111-4111-8111-111111111111"
HOUSE_1 = Path(__file__).resolve().parents[1] / "runs_100_rooms/seeds/house1.txt"
# Claude Code offers no way to turn this line off with a subscription login.
CLI_LINE = "You are a Claude agent, built on Anthropic's Claude Agent SDK."


@pytest.fixture
def capture_server(tmp_path):
    """A proxy that answers as the API host itself, so the CLI runs as it does for real, and refuses every other host."""
    openssl = shutil.which("openssl")
    if openssl is None:
        pytest.skip("OpenSSL is needed for the loopback HTTPS fixture")
    cert = tmp_path / "loopback-cert.pem"
    key = tmp_path / "loopback-key.pem"
    subprocess.run([
        openssl, "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "1",
        "-subj", "/CN=" + API_HOST, "-addext", "subjectAltName=DNS:" + API_HOST,
        "-addext", "basicConstraints=critical,CA:FALSE", "-keyout", str(key), "-out", str(cert),
    ], check=True, capture_output=True, timeout=10)
    tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    tls.load_cert_chain(cert, key)
    requests = []
    routes = []
    refusing = []           # the models that refuse

    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def do_CONNECT(self):
            if self.path != API_HOST + ":443":
                self.send_error(502)
                return
            self.send_response(200)
            self.end_headers()
            self.connection = tls.wrap_socket(self.connection, server_side=True)
            self.rfile = self.connection.makefile("rb")
            self.wfile = self.connection.makefile("wb", buffering=0)

        def do_GET(self):
            routes.append(self.path)
            # The CLI's account lookup gets the email address, so the test sees it if the CLI puts it in the prompt.
            account = {"account": {"uuid": ACCOUNT, "email": EMAIL}, "organization": {"uuid": ACCOUNT}}
            self.respond("application/json", json.dumps(account).encode())

        def do_POST(self):
            routes.append(self.path)
            raw = self.rfile.read(int(self.headers.get("Content-Length", 0)))
            if self.path.split("?", 1)[0] != "/v1/messages":
                self.respond("application/json", b"{}")
                return
            body = json.loads(raw)
            requests.append((self.headers.get("Authorization"), body))
            refused = body["model"] in refusing
            stop = ({"stop_reason": "refusal", "stop_details": {"type": "refusal", "category": "cyber", "explanation": "x"}}
                    if refused else {"stop_reason": "end_turn"})
            text = () if refused else (
                {"type": "content_block_start", "index": 0, "content_block": {"type": "text", "text": ""}},
                {"type": "content_block_delta", "index": 0, "delta": {"type": "text_delta", "text": "canned reply"}},
                {"type": "content_block_stop", "index": 0},
            )
            events = (
                {"type": "message_start", "message": {
                    "id": "msg_test", "type": "message", "role": "assistant", "model": body["model"], "content": [],
                    "stop_reason": None, "stop_sequence": None, "usage": {"input_tokens": 40, "output_tokens": 1}}},
                *text,
                {"type": "message_delta", "delta": {**stop, "stop_sequence": None},
                 "usage": {"output_tokens": 7}},
                {"type": "message_stop"},
            )
            stream = "".join("event: %s\ndata: %s\n\n" % (event["type"], json.dumps(event)) for event in events)
            self.respond("text/event-stream", stream.encode())

        def respond(self, content_type, body):
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *_):
            pass

    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield "http://127.0.0.1:%d" % server.server_port, cert, requests, routes, refusing
        finally:
            server.shutdown()
            thread.join()


def use_dummy_login(tmp_path, monkeypatch, proxy, cert):
    """A home folder with a made-up login and account; nothing of the real one is left in the environment."""
    home = tmp_path / "home"
    (home / ".claude").mkdir(parents=True)
    (home / ".claude" / ".credentials.json").write_text(json.dumps({"claudeAiOauth": {
        "accessToken": DUMMY_TOKEN, "refreshToken": DUMMY_TOKEN, "expiresAt": 4102444800000,
        "scopes": ["user:inference", "user:profile"], "subscriptionType": "max"}}))
    (home / ".claude.json").write_text(json.dumps({"oauthAccount": {
        "emailAddress": EMAIL, "accountUuid": ACCOUNT, "organizationUuid": ACCOUNT, "displayName": "x", "fullName": "x",
        "billingType": "stripe_subscription", "seatTier": None, "hasExtraUsageEnabled": False,
        "accountCreatedAt": "2025-01-01T00:00:00Z", "subscriptionCreatedAt": "2025-01-01T00:00:00Z",
        "ccOnboardingFlags": {}, "claudeCodeTrialEndsAt": None, "claudeCodeTrialDurationDays": None,
        "organizationName": "x", "organizationType": "claude_max", "organizationRateLimitTier": "x",
        "userRateLimitTier": None, "profileFetchedAt": 1}}))
    path = os.environ["PATH"]
    for name in list(os.environ):
        monkeypatch.delenv(name)
    for name, value in {"PATH": path, "HOME": str(home), "HTTPS_PROXY": proxy, "HTTP_PROXY": proxy,
                        "NODE_EXTRA_CA_CERTS": str(cert)}.items():
        monkeypatch.setenv(name, value)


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


@pytest.mark.parametrize(("model_name", "isolated", "template_path", "call"), [
    pytest.param("sonnet56", False, TEMPLATE_PATH, Call("all", 0), id="control"),
    *[pytest.param(name, True, TEMPLATE_PATH, Call("all", 0), id=name) for name in run_agents.MODEL_IDS],
    *[
        pytest.param("opus56", True, template, Call("step", 1), id=f"opus56-run{run}-step01")
        for run, template in (
            (1, TEMPLATE_PATH),
            (3, REFACTOR_TEMPLATE_PATH),
            (4, REFACTOR_COST_TEMPLATE_PATH),
            (5, COST_TEMPLATE_PATH),
        )
    ],
])
def test_claude_prompt_capture(tmp_path, capture_server, house_prompt, monkeypatch, model_name, isolated):
    if shutil.which("claude") is None:
        pytest.skip("Claude Code is needed to capture its request")

    proxy, cert, requests, routes, _ = capture_server
    use_dummy_login(tmp_path, monkeypatch, proxy, cert)
    model_id = run_agents.MODEL_IDS[model_name]
    if isolated:
        reply = run_agents.ask_claude(house_prompt, model_id, "medium")
        assert reply.text == "canned reply"
        assert reply.usage["output_tokens"] == 7
        assert reply.cut_off is False
        assert reply.metadata == {"answered_by": [model_id]}
    else:
        done = subprocess.run(["claude", "-p", "--model", model_id, "--effort", "medium", "--no-session-persistence"],
                              input=house_prompt, text=True, capture_output=True, cwd=tmp_path, timeout=30)
        assert done.returncode == 0, (routes, done.stderr, done.stdout[:1500])

    assert len(requests) == 1, routes
    authorization, body = requests[0]
    assert authorization == "Bearer " + DUMMY_TOKEN
    assert body["model"] == model_id
    assert body["output_config"]["effort"] == "medium"
    system = [block["text"] for block in body["system"]]
    messages = [(message["role"], block["text"]) for message in body["messages"]
                for block in ([{"text": message["content"]}] if isinstance(message["content"], str)
                              else message["content"])]
    if isolated:
        assert system == [CLI_LINE, run_agents.SYSTEM_PROMPT]
        assert messages == [("user", house_prompt)]
        assert not body.get("tools")
        assert "/api/oauth/profile" not in routes       # a lookup would bring the email address back
    else:       # without the adapter the CLI does add text, and the capture sees it
        assert ("user", house_prompt) in messages
        assert any(EMAIL in text for _, text in messages)
        assert body.get("tools")


@pytest.mark.parametrize("model_name", ["sonnet56", "opus56"])
def test_a_refused_prompt_is_a_failed_try_and_no_other_model_answers_it(tmp_path, capture_server, monkeypatch, model_name):
    if shutil.which("claude") is None:
        pytest.skip("Claude Code is needed to capture its request")

    proxy, cert, requests, _, refusing = capture_server
    use_dummy_login(tmp_path, monkeypatch, proxy, cert)
    model_id = run_agents.MODEL_IDS[model_name]
    refusing.append(model_id)
    reply = run_agents.ask_claude("a prompt", model_id, "medium")
    assert [body["model"] for _, body in requests] == [model_id]
    assert (reply.text, reply.metadata["failure"]) == ("", "refused by the safety filter")


def test_an_answer_from_another_model_never_builds_a_house(tmp_path):
    reply = run_agents.parse_claude_output(json.dumps({
        "is_error": False, "stop_reason": "end_turn", "result": "room R5 bedroom B2",
        "modelUsage": {"claude-opus-5-6": {}, "claude-opus-5-5": {}}}), "claude-opus-5-6")
    (tmp_path / "seeds").mkdir()
    (tmp_path / "seeds" / "house1.txt").write_text(HOUSE_1.read_text())
    previous_size = model.COLS
    model.set_grid_size(SIZE)
    try:
        saved = make_call(tmp_path, 1, Call("step", 1), lambda prompt: reply, "1.0")
    finally:
        model.set_grid_size(previous_size)
    assert not saved["accepted"]
    assert saved["agent_metadata"] == {"answered_by": ["claude-opus-5-5", "claude-opus-5-6"], "reply": "room R5 bedroom B2",
                                       "failure": "answered by claude-opus-5-5, claude-opus-5-6, not only by claude-opus-5-6"}
    assert outcome(saved).startswith("reply FAILED: answered by claude-opus-5-5")
