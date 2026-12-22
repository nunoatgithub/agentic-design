"""Inspect the real Antigravity CLI's model request without making a model call."""
import json
import os
import shutil
import subprocess
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

from house import agy_agent, model
from house.layout_format import parse_layout
from house.prompt import build_prompt
from house.run_100_rooms import (COST_TEMPLATE_PATH, REFACTOR_COST_TEMPLATE_PATH, REFACTOR_TEMPLATE_PATH,
                                 SIZE, TEMPLATE_PATH, Call, request, rooms_added)


MODEL = agy_agent.DEFAULT_MODEL
DUMMY_API_KEY = "localhost-capture-only"
HOUSE_1 = Path(__file__).resolve().parents[1] / "runs_100_rooms/seeds/house1.txt"


@pytest.fixture
def capture_server():
    requests = []
    routes = []
    config = {"finish_reason": "STOP", "text": "canned reply"}

    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def do_POST(self):
            routes.append(self.path)
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            requests.append((self.path, dict(self.headers), body))
            chunk = {
                "candidates": [{
                    "content": {"role": "model", "parts": [{"text": config["text"]}]},
                    "finishReason": config["finish_reason"],
                }],
                "usageMetadata": {
                    "promptTokenCount": 40,
                    "candidatesTokenCount": 7,
                    "thoughtsTokenCount": 3,
                    "cachedContentTokenCount": 5,
                    "totalTokenCount": 50,
                },
            }
            stream = "data: " + json.dumps(chunk) + "\n\n"
            raw = stream.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Connection", "close")
            self.end_headers()
            self.wfile.write(raw)

        def log_message(self, *_):
            pass

    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield "http://127.0.0.1:%d" % server.server_port, requests, routes, config
        finally:
            server.shutdown()
            thread.join()


def agy_test_environment(tmp_path, server_url):
    home = tmp_path / "agy-home"
    home.mkdir()
    # Give the child no real credentials and route non-loopback proxy traffic to a closed port.
    return {
        "PATH": os.environ["PATH"],
        "HOME": str(home),
        "GEMINI_API_KEY": DUMMY_API_KEY,
        "GOOGLE_GEMINI_BASE_URL": server_url,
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
    pytest.param("gemini-4-carbon", True, REFACTOR_COST_TEMPLATE_PATH, Call("all", 0), id="carbon-run4-all00"),
    pytest.param("gemini-4-hydrogen", True, REFACTOR_COST_TEMPLATE_PATH, Call("step", 1), id="hydrogen-run4-step01"),
    *[
        pytest.param(MODEL, True, template, call, id=f"neon-run{run}-{call}")
        for run, template in (
            (1, TEMPLATE_PATH),
            (3, REFACTOR_TEMPLATE_PATH),
            (4, REFACTOR_COST_TEMPLATE_PATH),
            (5, COST_TEMPLATE_PATH),
        )
        for call in (Call("all", 0), Call("step", 1))
    ],
])
def test_agy_prompt_capture(tmp_path, capture_server, house_prompt, monkeypatch, model_id, isolated):
    if shutil.which("agy") is None:
        pytest.skip("Antigravity CLI (agy) is needed to capture its request")

    server_url, requests, routes, _ = capture_server
    env = agy_test_environment(tmp_path, server_url)
    byok_flag = ["--settings", '{"modelProvider":"gemini"}']

    if isolated:
        real_command = agy_agent.agy_exec_command

        def local_command(prompt, selected_model, effort):
            cmd = real_command(prompt, selected_model, effort)
            return [*cmd[:-1], *byok_flag, cmd[-1]]

        monkeypatch.setattr(agy_agent, "agy_environment", lambda: env)
        monkeypatch.setattr(agy_agent, "agy_exec_command", local_command)
        monkeypatch.setattr(agy_agent, "TIMEOUT_SECONDS", 30)
        reply = agy_agent.ask_agy(house_prompt, model_id, "medium")
        assert reply.text == "canned reply"
        assert reply.usage["input_tokens"] == 35
        assert reply.usage["cache_read_input_tokens"] == 5
        assert reply.usage["output_tokens"] == 10
        assert reply.usage["thinking_tokens"] == 3
        assert reply.usage["cost_usd"] is None
        assert reply.cut_off is False
    else:
        done = subprocess.run([
            "agy", "--no-server", "--disable-slash-commands",
            "--model", model_id, "--effort", "medium",
            "--output-format", "json", *byok_flag,
            "--print=" + house_prompt,
        ], cwd=tmp_path, env=env, capture_output=True, text=True, timeout=30)
        assert done.returncode == 0, (routes, done.stderr, done.stdout[:1500])

    assert len(requests) == 1, routes
    path, _, body = requests[0]
    assert path == f"/v1beta/models/{model_id}:streamGenerateContent?alt=sse"
    assert body["generationConfig"]["thinkingConfig"]["thinkingLevel"] == "MEDIUM"

    user_parts = [part["text"] for item in body["contents"] if item["role"] == "user" for part in item["parts"]]
    assert any(f"<USER_REQUEST>\n{house_prompt}\n</USER_REQUEST>" in text for text in user_parts)

    tool_names = [fn["name"] for group in body.get("tools", []) for fn in group.get("functionDeclarations", [])]
    system_text = "\n".join(part.get("text", "") for part in body.get("systemInstruction", {}).get("parts", []))
    if isolated:
        assert tool_names == ["manage_task"]
        assert not body.get("systemInstruction")
    else:
        assert "read_file" in tool_names
        assert "run_command" in tool_names
        assert "<identity>" in system_text


def test_agy_mock_server_handles_max_tokens_cutoff(tmp_path, capture_server, monkeypatch):
    if shutil.which("agy") is None:
        pytest.skip("Antigravity CLI (agy) is needed to test truncation")

    server_url, requests, _, config = capture_server
    config["finish_reason"] = "MAX_TOKENS"
    config["text"] = "partial script"
    env = agy_test_environment(tmp_path, server_url)
    real_command = agy_agent.agy_exec_command

    def local_command(prompt, selected_model, effort):
        cmd = real_command(prompt, selected_model, effort)
        return [*cmd[:-1], "--settings", '{"modelProvider":"gemini"}', cmd[-1]]

    monkeypatch.setattr(agy_agent, "agy_environment", lambda: env)
    monkeypatch.setattr(agy_agent, "agy_exec_command", local_command)
    monkeypatch.setattr(agy_agent, "TIMEOUT_SECONDS", 30)

    reply = agy_agent.ask_agy("add: bedroom", MODEL, "medium")
    assert reply.cut_off is True
    assert reply.text == ""
    assert len(requests) >= 1


def test_agy_output_distinguishes_truncation_from_failed_authentication():
    def failed(message):
        return json.dumps({
            "conversation_id": "conv-1",
            "status": "ERROR",
            "response": "",
            "error": message,
            "duration_seconds": 0.1,
            "num_turns": 1,
            "usage": {"input_tokens": 10, "output_tokens": 5, "thinking_tokens": 2, "cache_read_tokens": 0},
            "finished_reason": "error",
        })

    cutoff = agy_agent.parse_agy_output(
        failed("A response attempt was discarded because its combined reasoning and output exceeded the output token limit"),
        returncode=3,
    )
    assert cutoff.cut_off is True
    assert cutoff.text == ""
    assert cutoff.usage["output_tokens"] == 5

    with pytest.raises(RuntimeError, match="unauthenticated"):
        agy_agent.parse_agy_output(failed("unauthenticated: please run agy login"), returncode=3)


def test_agy_environment_strips_api_and_gateway_overrides(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "secret")
    monkeypatch.setenv("GOOGLE_GEMINI_BASE_URL", "https://example.invalid")
    monkeypatch.setenv("AGY_LLM_GATEWAY_URL", "https://gateway.invalid")
    env = agy_agent.agy_environment()
    assert "GEMINI_API_KEY" not in env
    assert "GOOGLE_GEMINI_BASE_URL" not in env
    assert "AGY_LLM_GATEWAY_URL" not in env
