"""Use the Antigravity CLI's saved login for a single text-only house prompt."""
from __future__ import annotations

import json
import os
import subprocess
import tempfile
from pathlib import Path
from typing import Dict, List

from .run_agents import Reply

MODEL_IDS = {
    "neon": "gemini-4-neon",
    "carbon": "gemini-4-carbon",
    "helium": "gemini-helium",
    "hydrogen": "gemini-4-hydrogen",
}
DEFAULT_MODEL = "gemini-4-neon"
AGENT_NAME = "prompt-only"
TIMEOUT_SECONDS = 3600
CUT_OFF_MARKERS = ("exceeded the output token limit", "output token limit", "max_tokens")


def agy_environment() -> Dict[str, str]:
    # Keep the saved Antigravity login. Remove per-process API/gateway overrides.
    overrides = {
        "GEMINI_API_KEY",
        "GOOGLE_API_KEY",
        "GOOGLE_GEMINI_BASE_URL",
        "AGY_LLM_GATEWAY_URL",
        "AGY_LLM_GATEWAY_API_KEY",
        "AGY_LLM_GATEWAY_WIRE_PROTOCOL",
        "AGY_LLM_GATEWAY_CA_CERT",
    }
    return {name: value for name, value in os.environ.items() if name not in overrides}


def _agy_bin() -> str:
    return os.environ.get("AGY_BIN") or "agy"


def agy_cli_version() -> str:
    return subprocess.run(
        [_agy_bin(), "--version"], env=agy_environment(), capture_output=True, text=True, check=True, timeout=30
    ).stdout.strip()


def write_prompt_only_agent(workdir: Path) -> Path:
    agent_dir = workdir / ".agents" / "agents"
    agent_dir.mkdir(parents=True, exist_ok=True)
    agent_file = agent_dir / (AGENT_NAME + ".md")
    agent_file.write_text(
        "---\n"
        f"name: {AGENT_NAME}\n"
        "description: Prompt-only agent with no tools\n"
        "mainAgent: true\n"
        "excludeDefaultComponents: true\n"
        "tools: []\n"
        "skills: []\n"
        "---\n",
        encoding="utf-8",
    )
    return agent_file


def agy_exec_command(prompt: str, model_id: str, effort: str) -> List[str]:
    return [
        _agy_bin(),
        "--no-server",
        "--disable-slash-commands",
        "--agent",
        AGENT_NAME,
        "--model",
        model_id,
        "--effort",
        effort,
        "--output-format",
        "json",
        "--print=" + prompt,
    ]


def parse_agy_output(stdout: str, stderr: str = "", returncode: int = 0) -> Reply:
    data = json.loads(stdout)
    status = str(data.get("status", ""))
    error = str(data.get("error") or stderr.strip() or "")
    usage = data.get("usage") or {}
    duration_seconds = data.get("duration_seconds")
    reply_usage = {
        "input_tokens": usage.get("input_tokens"),
        "cache_creation_input_tokens": None,
        "cache_read_input_tokens": usage.get("cache_read_tokens"),
        "output_tokens": usage.get("output_tokens"),
        "thinking_tokens": usage.get("thinking_tokens"),
        "cost_usd": None,
        "duration_ms": round(duration_seconds * 1000) if isinstance(duration_seconds, (int, float)) else None,
    }
    metadata = {
        "conversation_id": data.get("conversation_id"),
        "status": status,
        "num_turns": data.get("num_turns"),
        "finished_reason": data.get("finished_reason"),
    }
    if returncode or status != "SUCCESS":
        lowered = error.lower()
        if any(marker in lowered for marker in CUT_OFF_MARKERS):
            metadata["failure"] = error
            return Reply("", reply_usage, cut_off=True, metadata=metadata)
        raise RuntimeError("agy failed: " + (error or "unknown error")[:500])
    response = data.get("response")
    if not isinstance(response, str):
        raise RuntimeError("agy returned no response text")
    return Reply(response.rstrip("\n"), reply_usage, metadata=metadata)


def ask_agy(prompt: str, model_id: str = DEFAULT_MODEL, effort: str = "medium") -> Reply:
    env = agy_environment()
    with tempfile.TemporaryDirectory(prefix="house-agy-") as workdir:
        write_prompt_only_agent(Path(workdir))
        done = subprocess.run(
            agy_exec_command(prompt, model_id, effort),
            cwd=workdir,
            env=env,
            capture_output=True,
            text=True,
            timeout=TIMEOUT_SECONDS,
        )
    try:
        return parse_agy_output(done.stdout, done.stderr, done.returncode)
    except json.JSONDecodeError as error:
        detail = (done.stderr or done.stdout).strip()[:500]
        raise RuntimeError("agy returned malformed JSON: " + detail) from error
