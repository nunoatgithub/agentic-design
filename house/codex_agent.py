"""Use the Codex CLI's saved ChatGPT login for a single text-only house prompt."""
from __future__ import annotations

import json
import os
import subprocess
import tempfile
from pathlib import Path
from typing import Dict, List

from .run_agents import Reply

DEFAULT_MODEL = "gpt-6.2-sol"
TIMEOUT_SECONDS = 3600


def codex_environment() -> Dict[str, str]:
    # Keep the saved ChatGPT login. Remove per-process API credentials and provider overrides.
    overrides = {"CODEX_API_KEY", "OPENAI_API_KEY", "OPENAI_BASE_URL", "CODEX_CHATGPT_BASE_URL"}
    return {name: value for name, value in os.environ.items() if name not in overrides}


def codex_cli_version() -> str:
    return subprocess.run(["codex", "--version"], env=codex_environment(), capture_output=True,
                          text=True, check=True, timeout=30).stdout.strip()


def check_codex_chatgpt_login() -> None:
    status = subprocess.run(["codex", "login", "status"], env=codex_environment(),
                            capture_output=True, text=True, timeout=30)
    if status.returncode or "Logged in using ChatGPT" not in status.stdout + status.stderr:
        raise RuntimeError("The Codex adapter requires a ChatGPT login through codex login.")


def write_prompt_only_catalog(path: Path, model_id: str, env: Dict[str, str]) -> None:
    result = subprocess.run(["codex", "debug", "models", "--bundled"], cwd=path.parent, env=env,
                            capture_output=True, text=True, check=True, timeout=30)
    model = next((entry for entry in json.loads(result.stdout)["models"] if entry["slug"] == model_id), None)
    if model is None:
        raise RuntimeError("The installed Codex CLI has no bundled entry for model %r." % model_id)

    # Codex selects the model's catalog tool mode and delegation settings before its feature flags.
    model.update(tool_mode="direct", multi_agent_version="disabled", experimental_supported_tools=[],
                 supports_search_tool=False, node_repl_disabled=True, base_instructions="")
    model.pop("apply_patch_tool_type", None)
    if model.get("model_messages"):
        model["model_messages"]["instructions_template"] = ""
    path.write_text(json.dumps({"models": [model]}), encoding="utf-8")


def codex_exec_command(model_id: str, effort: str, catalog: Path) -> List[str]:
    return [
        "codex", "exec", "--ephemeral", "--skip-git-repo-check", "--ignore-user-config", "--json",
        "--model", model_id, "--sandbox", "read-only",
        "-c", 'approval_policy="never"',
        "-c", 'forced_login_method="chatgpt"',
        "-c", 'model_provider="openai"',
        "-c", "model_reasoning_effort=" + json.dumps(effort),
        "-c", "model_catalog_json=" + json.dumps(str(catalog)),
        "-c", "include_environment_context=false",
        "-c", "include_permissions_instructions=false",
        "-c", "include_collaboration_mode_instructions=false",
        "-c", "include_apps_instructions=false",
        "-c", "skills.bundled.enabled=false",
        "-c", "skills.include_instructions=false",
        "-c", "tools.experimental_request_user_input.enabled=false",
        "-c", 'web_search="disabled"',
        "--enable", "skip_host_skill_discovery",
        "--disable", "apps",
        "--disable", "plugins",
        "--disable", "memories",
        "--disable", "shell_tool",
        "--disable", "view_image",
        "--disable", "image_generation",
        "--disable", "sleep_tool",
        "--disable", "goals",
        "--disable", "multi_agent",
        "--disable", "multi_agent_v2",
    ]


def parse_codex_output(stdout: str, stderr: str = "", returncode: int = 0) -> Reply:
    events = [json.loads(line) for line in stdout.splitlines() if line.strip()]
    completed = next((event for event in reversed(events) if event["type"] == "turn.completed"), None)
    message = next((event["item"]["text"] for event in reversed(events)
                    if event["type"] == "item.completed" and event["item"]["type"] == "agent_message"), None)
    failed = next((event["error"] for event in reversed(events) if event["type"] == "turn.failed"), {})
    error = failed.get("message") or stderr.strip() or "missing completed turn or final agent message"
    usage = (completed or {}).get("usage") or {}
    reply_usage = {
        "input_tokens": usage.get("input_tokens"),
        "cache_read_input_tokens": usage.get("cached_input_tokens"),
        "output_tokens": usage.get("output_tokens"),
        "thinking_tokens": usage.get("reasoning_output_tokens"),
        "cost_usd": None,
    }
    if returncode or completed is None or message is None:
        if any(reason in error.lower() for reason in ("max_output_tokens", "output token limit")):
            return Reply("", reply_usage, cut_off=True)
        raise RuntimeError("Codex failed: " + error[:500])
    return Reply(message, reply_usage)


def ask_codex(prompt: str, model_id: str, effort: str) -> Reply:
    env = codex_environment()
    with tempfile.TemporaryDirectory(prefix="house-codex-") as workdir:
        catalog = Path(workdir) / "model-catalog.json"
        write_prompt_only_catalog(catalog, model_id, env)
        done = subprocess.run([*codex_exec_command(model_id, effort, catalog), "-"], cwd=workdir,
                              env=env, input=prompt, capture_output=True, text=True, timeout=TIMEOUT_SECONDS)
    try:
        return parse_codex_output(done.stdout, done.stderr, done.returncode)
    except json.JSONDecodeError as error:
        raise RuntimeError("Codex returned malformed JSONL.") from error
