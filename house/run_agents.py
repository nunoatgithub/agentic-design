"""Run the whole experiment with real agents: python -m house.run_agents [--chains 3] [--max-tries 3]

Each agent is a fresh `claude -p` call: the chosen model and effort, no tools, no memory, no settings, no MCP
servers, no saved session, and an empty working folder. It gets the prompt and one line Claude Code always
adds to the system prompt (tests/test_claude_prompt.py checks there is nothing else), and its reply is sent
to the server exactly as written. If a step fails (script rejected or house invalid) the step is tried again
with another fresh agent, up to --max-tries; a chain stops when a step still fails.
Model and effort go in the run labels, so a later run with other settings is kept apart in the report.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Dict, Optional, Sequence, Union

from . import experiment
from .experiment import EFFORT, MODEL, Label, attach_usage, load_runs, request_for, send
from .prompt import build_prompt

MODEL_IDS = {"sonnet55": "claude-sonnet-5-5", "opus55": "claude-opus-5-5", "fable52": "claude-fable-5-2",
             "sonnet56": "claude-sonnet-5-6", "opus56": "claude-opus-5-6",
             "haiku55": "claude-haiku-5-5"}
SYSTEM_PROMPT = "You are a helpful assistant."
MAX_OUTPUT_TOKENS = 128000           # the most the model allows, thinking included
CUT_OFF = "output token maximum"     # in Claude Code's error when a reply goes over the limit


@dataclass
class Reply:
    text: str
    usage: Dict[str, Any]       # tokens and cost, when the agent reports them
    cut_off: bool = False       # the reply went over MAX_OUTPUT_TOKENS, so there is no text
    metadata: Optional[Dict[str, Any]] = None


def parse_claude_output(stdout: str, model_id: str) -> Reply:
    """The agent's answer, what it cost and which models gave it, from `claude -p --output-format json`.

    A reply refused by the safety filter, or given by any model but the one asked for, is a failed try: it has no text,
    and its metadata says why.
    """
    data = json.loads(stdout)
    text = str(data.get("result"))
    cut_off = bool(data.get("is_error")) and CUT_OFF in text
    refused = data.get("stop_reason") == "refusal"
    if data.get("is_error") and not cut_off and not refused:
        raise RuntimeError("claude failed: " + text[:500])
    answered_by = sorted(data.get("modelUsage") or {})
    metadata = {"answered_by": answered_by}
    if refused:
        metadata.update(failure="refused by the safety filter", reply=text)
    elif not cut_off and answered_by != [model_id]:
        metadata.update(failure="answered by %s, not only by %s" % (", ".join(answered_by) or "an unnamed model", model_id), reply=text)
    u = data.get("usage") or {}
    return Reply("" if cut_off or "failure" in metadata else text, {
        "input_tokens": u.get("input_tokens", 0),
        "cache_creation_input_tokens": u.get("cache_creation_input_tokens", 0),
        "cache_read_input_tokens": u.get("cache_read_input_tokens", 0),
        "output_tokens": u.get("output_tokens", 0),
        "thinking_tokens": (u.get("output_tokens_details") or {}).get("thinking_tokens", 0),
        "cost_usd": data.get("total_cost_usd", 0),
        "duration_ms": data.get("duration_ms", 0),
    }, cut_off, metadata)


def claude_environment(config_folder: Path) -> Dict[str, str]:
    """Everything Claude Code can be told not to add to the prompt, turned off, and no other model answering instead.

    The email address comes from the account record in Claude Code's config, and a missing, partial or old record is
    looked up again. So the agent gets a config folder of its own, with only that record: complete, fresh, no email.
    """
    saved = os.environ.get("CLAUDE_CONFIG_DIR")
    account = json.loads((Path(saved or Path.home()) / ".claude.json").read_text()).get("oauthAccount")
    if account:
        account = {**account, "profileFetchedAt": int(time.time() * 1000)}
        account.pop("emailAddress", None)
        (config_folder / ".claude.json").write_text(json.dumps({"oauthAccount": account}))
    return {
        **os.environ,
        "CLAUDE_CONFIG_DIR": str(config_folder),
        "CLAUDE_SECURESTORAGE_CONFIG_DIR": saved or str(Path.home() / ".claude"),   # the login stays where it is
        "CLAUDE_CODE_DISABLE_ENVIRONMENT_INFO": "1",                # folder, system, model name, advice on files and curl
        "CLAUDE_CODE_DISABLE_CURRENT_DATE": "1",
        "CLAUDE_CODE_ATTRIBUTION_HEADER": "0",                      # the billing line in the system prompt
        "CLAUDE_CODE_TOTAL_TOKENS_REMINDER_AFTER_USER_TURN": "0",   # a line of tokens left, sent to Haiku
        "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1",            # no feature flags fetched, which could add text
        "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1",
        "CLAUDE_CODE_DISABLE_REFUSAL_FALLBACK": "1",                # else an older model answers a refused prompt, unannounced
        "CLAUDE_CODE_DISABLE_REFUSAL_RETRY": "1",                   # a refusal is one failed try, not two requests
        "CLAUDE_CODE_MAX_OUTPUT_TOKENS": str(MAX_OUTPUT_TOKENS),
    }


def ask_claude(prompt: str, model_id: str, effort: str) -> Reply:
    with tempfile.TemporaryDirectory() as empty_folder, tempfile.TemporaryDirectory() as config_folder:
        done = subprocess.run(
            ["claude", "-p", "--model", model_id, "--effort", effort, "--tools", "",
             "--no-session-persistence", "--disable-slash-commands", "--setting-sources", "",
             "--strict-mcp-config", "--system-prompt", SYSTEM_PROMPT, "--output-format", "json"],
            input=prompt, capture_output=True, text=True, timeout=3600, cwd=empty_folder,
            env=claude_environment(Path(config_folder)),
        )
    try:
        return parse_claude_output(done.stdout, model_id)     # a cut-off reply exits with 1 but is still a reply
    except ValueError:
        raise RuntimeError("claude failed: " + (done.stderr or done.stdout).strip()[:500])


def run_chain(chain: int, model: str, effort: str, runs_dir: Path, server: str, max_tries: int,
              ask: Callable[[str], Union[str, Reply]], log: Callable[[str], None] = print, steps: Optional[Sequence[str]] = None,
              hallways: bool = False) -> bool:
    for step in steps or experiment.STEPS:
        label = Label(model, effort, chain, step)
        for attempt in range(1, max_tries + 1):
            layout_text, request = request_for(step, load_runs(runs_dir), label)
            answer = ask(build_prompt(layout_text, request, hallways=hallways))
            reply, usage = (answer.text, answer.usage) if isinstance(answer, Reply) else (answer, None)
            replies = runs_dir / "replies"
            replies.mkdir(parents=True, exist_ok=True)
            (replies / ("%s-try%d.txt" % (label, attempt))).write_text(reply)
            outcome = send(label, reply, runs_dir, server, hallways)
            if usage:
                attach_usage(runs_dir, label, usage)
            log("%s try %d: %s" % (label, attempt, outcome))
            if outcome.endswith("valid.") and "INVALID" not in outcome:
                break
        else:
            log("%s still failing after %d tries: chain %d stops here" % (label, max_tries, chain))
            return False
    return True


def main(argv: Sequence[str]) -> int:
    parser = argparse.ArgumentParser(description="Run the experiment with real agents")
    parser.add_argument("--chains", type=int, default=3)
    parser.add_argument("--first-chain", type=int, default=1)
    parser.add_argument("--max-tries", type=int, default=3)
    parser.add_argument("--steps", nargs="+", choices=experiment.STEPS, default=list(experiment.STEPS), help="run only these steps")
    parser.add_argument("--model", default=MODEL, help="one of: " + ", ".join(MODEL_IDS))
    parser.add_argument("--effort", default=EFFORT)
    parser.add_argument("--hallways", action="store_true", help="a run that allows hallways (prompt and rules)")
    parser.add_argument("--runs", type=Path, default=Path("runs"))
    parser.add_argument("--server", default="http://127.0.0.1:8000")
    args = parser.parse_args(argv)
    if args.model not in MODEL_IDS:
        parser.error("unknown model %r; known: %s" % (args.model, ", ".join(MODEL_IDS)))
    ask = lambda prompt: ask_claude(prompt, MODEL_IDS[args.model], args.effort)   # a Reply: text plus token usage
    for chain in range(args.first_chain, args.first_chain + args.chains):
        run_chain(chain, args.model, args.effort, args.runs, args.server, args.max_tries, ask, steps=args.steps, hallways=args.hallways)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
