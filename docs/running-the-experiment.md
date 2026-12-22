# Running the experiment

How to run chains of agents, where the data and analysis plan of each run are kept, and how to rebuild the report.
The house world itself (language, rules, scores) is defined in the [study design](study-design.md).

## Setup

Python 3.9 or later. The code uses only the standard library; the tests need pytest.

```
python3 -m venv .venv && .venv/bin/pip install pytest
.venv/bin/python -m pytest -q
```

The 5×5 agents are called through the Claude Code CLI (`claude -p`), which must be installed and logged in. The
15×15 runner can also use GitHub Copilot CLI, the Codex CLI or the DeepSeek API (see below).

## One chain

One **chain** is ten fresh agents. The patch requests alternate between bedrooms and bathrooms, and they only add:
what to demolish or rebuild along the way is the agent's own decision.

| Step | Agent starts from | Request |
|---|---|---|
| A | empty grid | `build: living room, kitchen, bedroom, bathroom` (one bedroom) |
| B, D, F, H | the previous agent's house | `add: bedroom` |
| C, E, G | the previous agent's house | `add: bathroom` |
| I | empty grid | `build: living room, kitchen, bedroom x5, bathroom x4`: A's rooms plus every room added by B to H. It does not depend on what the patching agents actually built. |
| J | A's house | `add: bedroom x4, bathroom x3`: everything B to H added one by one, asked for in a single request. Run after A; J does not depend on B to H. |

The question is whether the house patched step by step (H), the house patched in one go (J) and the house planned from
scratch (I) differ on the four scores. The requests and the steps are defined at the top of `house/experiment.py`.

## Agent settings

The same for every agent in a run:

- **Model and effort:** Claude Sonnet 5.5 at medium effort, unless the run says otherwise. Every record is labelled
  with model, effort, chain and step, such as `sonnet55-medium-c1-B`, so runs with other settings stay apart.
- **A fresh agent for every step:** a new `claude -p` call with no tools, no memory, no settings, no MCP servers, no
  saved session and an empty working folder. The agent gets the prompt and one line that Claude Code always adds to
  the system prompt, and answers with text. `tests/test_claude_prompt.py` captures the request from the real CLI at a
  localhost mock, with a dummy login, and fails if anything else is added. When the safety filter refuses a prompt,
  Claude Code by default lets an older model answer it without saying so. The adapter turns that off, and since
  22 December 2026 each record names the models that answered (`agent_metadata.answered_by`). A refusal, or an answer
  from any other model, is a failed try. Claude records made before that do not show which model answered.
- **No feedback:** the reply is sent to the server exactly as written. If the script is rejected or the house is
  invalid, the step is tried again with another fresh agent, up to `--max-tries` (default 3), and a chain stops when a
  step still fails. Every try is recorded; only the last valid house is measured and passed on.

## Running with agents

Start the server in its own terminal, with the folder the run's data go to, and leave it running:

```
.venv/bin/python -m house.server --runs runs_new
```

Then run the chains:

```
.venv/bin/python -m house.run_agents --chains 6 --effort medium --runs runs_new
```

| Option | Meaning |
|---|---|
| `--chains`, `--first-chain` | how many chains, and the number of the first one (to add chains to a run) |
| `--steps` | run only these steps, e.g. `--steps I J` |
| `--model`, `--effort` | the agent, e.g. `--model opus55 --effort high` (default `sonnet55`, `medium`) |
| `--hallways` | a run that allows hallways: the agents get `house/prompt_template_hallways.txt` and the server lets their scripts place hallways |
| `--max-tries` | tries per step before the chain stops |

Every script sent is saved in the data folder as one JSON record (`run_0001.json`), with a copy to read in a text
editor (`run_0001.txt`: the script and the drawing). The agents' raw replies are in `replies/`. Each record also holds
the token usage and dollar cost of the agent call that wrote it (`agent_usage`); failed tries count, because they cost
tokens too.

## 70-to-100-room chains

`house.run_100_rooms` runs the separate 15×15 experiment ([The 70-to-100-room runs](study-design.md#the-70-to-100-room-runs)). Its records
use the same JSON shape as other runs: script, request, layout, validity, scores and agent metadata. Claude records
include token usage and dollar cost. Copilot CLI records use `agent_cli`, `agent_version`, `model`, `model_label`,
and `effort`; raw Copilot usage events are kept under `agent_metadata.copilot_usage_events`. When Copilot does not
report token counts or a dollar cost, those `agent_usage` values are null rather than estimated.
Each record also saves the time spent waiting for that call as `call_duration_ms` and the chain's elapsed wall time
as `chain_elapsed_ms`, with `chain_started_at` identifying its start. If a chain resumes from older records without
timing metadata, its elapsed time is marked estimated.

The 15×15 runs generally number chains in blocks of four, using `house + 4k` for block `k` starting at zero.
GPT-6.2 Sol uses chains 21–24. For house 1, use chain 25 for GPT-6.2 Astra, chain 26 for GPT-6.3 Astra, chain 29 for
Gemini 4 Neon, chain 33 for Gemini Helium, chain 37 for Sonnet 5.6 and chain 41 for Opus 5.6.

In run 3, Sonnet 5.6 (chain 37, house 1) was given up at step 6, with five steps built. Its replies kept wrapping the
script in a code block, once with an explanation too, and the runner rejects that: 12 of its 17 tries failed this way,
three at step 1, three at steps 3 to 5 and six at step 6. The chain stopped at step 1 and at step 6, and each time the
three failed calls were moved to `runs_100_rooms_refactor/removed/round<N>/` so that it could go on with three new
tries; it then stopped at step 6 for good. The runner and the viewer ignore that folder. The report counts its calls as
failed tries, and must tell this story once Sonnet 5.6 is added to it.

In runs 1, 4 and 5, Sonnet 5.6 (chain 37) made its 30 one-room steps first and the all-at-once calls afterwards. The
very first of these, `all00`, failed all three tries in each run, always with the script in a code block. The runner
then still went on after such a failure; since 22 December 2026 it stops the chain, as for a one-room step, and the
three chains would have ended there. Run 4 was interrupted at `all19` and run 5 at `all13`; run 1 had reached the end.
The all-at-once calls made after `all00` are kept.

### Codex with a ChatGPT subscription

`--agent codex` uses the saved ChatGPT login from `codex login`. It defaults to `gpt-6.2-sol` at medium
effort, starts a fresh Codex process for each prompt, and uses a temporary copy of the bundled model entry
with its instructions and tools disabled. Records identify the harness as `codex-cli` and leave dollar cost
unset. Codex uses the existing condition folder and its seeds. Run 4 uses chain 21 for Sol on house 1.

```bash
.venv/bin/python -m pytest -q tests/test_codex_prompt.py
.venv/bin/python -m house.run_100_rooms --agent codex --model gpt-6.2-sol --effort medium \
  --refactor --cost --house 1 --chain 21 --max-calls 2
```

The first command captures the request from the real CLI at a localhost mock with dummy ChatGPT credentials.
The prompt checks passed with Codex CLI 0.175.0 for GPT-6.2 and 0.177.4 for GPT-6.3. Rerun it after upgrading Codex. The second command makes subscription
calls. The cap counts retries, and repeating the command resumes from the saved chain. Omit the cap to
finish the selected chain.

For GPT-6.3 Astra on house 1, use chain 26. The four commands below run the hallway, reorganising,
reorganising with cost and cost-only conditions (runs 1, 3, 4 and 5 respectively).

```bash
.venv/bin/python -u -m house.run_100_rooms --agent codex --model gpt-6.3-astra --effort medium \
  --house 1 --chain 26
.venv/bin/python -u -m house.run_100_rooms --agent codex --model gpt-6.3-astra --effort medium \
  --house 1 --chain 26 --refactor
.venv/bin/python -u -m house.run_100_rooms --agent codex --model gpt-6.3-astra --effort medium \
  --house 1 --chain 26 --refactor --cost
.venv/bin/python -u -m house.run_100_rooms --agent codex --model gpt-6.3-astra --effort medium \
  --house 1 --chain 26 --cost
```

Add `--steps-only` to run just the one-room steps. Repeating the command without that flag fills in
the missing all-at-once calls from the saved layouts.

For Run 4 on house 1 with GPT-6.2 Astra at medium effort, use chain 25. The runner uses the original
seed and saves the records in `runs_100_rooms_refactor_cost`.

```bash
.venv/bin/python -u -m house.run_100_rooms --agent codex --model gpt-6.2-astra --effort medium \
  --refactor --cost --house 1 --chain 25
```

For Run 1, use chain 21 on house 1 and chain 22 on house 2. Hallways are allowed and edits are free.
The runner reads the seed and saves the records in `runs_100_rooms`.

```bash
.venv/bin/python -u -m house.run_100_rooms --agent codex --model gpt-6.2-sol --effort medium \
  --house 1 --chain 21
.venv/bin/python -u -m house.run_100_rooms --agent codex --model gpt-6.2-sol --effort medium \
  --house 2 --chain 22
```

### Antigravity CLI (`--agent agy`)

`--agent agy` uses the saved Antigravity login from `agy login`. It defaults to `neon` (`gemini-4-neon`) at medium
effort, runs each call in a fresh temporary directory with a generated `.agents/agents/prompt-only.md`
(`excludeDefaultComponents: true`, `tools: []`, empty system prompt body), and identifies the harness as `agy-cli`
with dollar cost left unset. Set `AGY_BIN` to pin a specific binary path across a chain.

```bash
.venv/bin/python -m pytest -q tests/test_agy_prompt.py
.venv/bin/python -u -m house.run_100_rooms --agent agy --model neon --effort medium \
  --house 1 --chain 29
.venv/bin/python -u -m house.run_100_rooms --agent agy --model helium --effort medium \
  --house 1 --chain 33
```

The first command captures the request from the real `agy` CLI at a localhost mock server with dummy credentials;
checks passed with Antigravity CLI 1.6.1 and 1.6.2. Neon used chain 29 (runs 1, 4 and 5 full; run 3 `--steps-only`)
and Helium used chain 33 (runs 1, 3, 4 and 5 full), all on `agy-cli 1.6.1`.

The no-hallways run has twelve chains, three per seed house, all in one folder: chains 1–4 and 9–12 use Sonnet 5.5,
chains 5–8 use GPT-6 Luna. Chain number and seed-house number are separate: chain 5 and chain 9 both start from seed
house 1. Records are told apart by the label prefix (`sonnet55`, `gpt6luna`) and the `model` field, so filter by
model before analysing:

```
.venv/bin/python -m house.run_100_rooms --runs runs_100_rooms_no_hallways --no-hallways --house 1 --chain 9
.venv/bin/python -m house.run_100_rooms --agent copilot --model gpt-6-luna --effort medium \
  --no-hallways --house 1 --chain 5
```

Houses 2–4 take chains 10–12 (Sonnet 5.5) and 6–8 (GPT-6 Luna). Report the two models separately. Copilot billing is reported by the CLI in AI credits or
premium requests, depending on the account, and is not converted into Claude-style dollar costs.

The reorganising run has one Sonnet 5.5 chain per seed house:

```
.venv/bin/python -m house.run_100_rooms --runs runs_100_rooms_refactor --refactor [--house 1]
```

The cost run is the reorganising run with every command priced. It has four Sonnet 5.5 chains, 5–8, one per seed
house, and two DeepSeek flash chains, 1 and 3, on seed houses 1 and 3:

```
.venv/bin/python -m house.run_100_rooms --refactor --cost --effort medium --house 1 --chain 5
.venv/bin/python -m house.run_100_rooms --refactor --cost --agent deepseek --effort low --house 1 --chain 1
```

Houses 2–4 take Sonnet chains 6–8; house 3 takes DeepSeek flash chain 3.

The cost-only run is the hallway run with every command priced. It has two Sonnet 5.5 chains, 5 and 7, and two
DeepSeek flash chains, 1 and 3, on seed houses 1 and 3:

```
.venv/bin/python -m house.run_100_rooms --cost --effort medium --house 1 --chain 5
.venv/bin/python -m house.run_100_rooms --cost --agent deepseek --effort low --house 1 --chain 1
```

House 3 takes Sonnet chain 7 and DeepSeek flash chain 3.

For Run 5 with GPT-6.2 Sol at medium effort, use chains 21–24 for houses 1–4, respectively.
For GPT-6.2 Astra at medium effort on house 1, use chain 25.
The runner reads the seed and saves the records in `runs_100_rooms_cost`.

```bash
.venv/bin/python -u -m house.run_100_rooms --agent codex --model gpt-6.2-sol --effort medium \
  --cost --house 1 --chain 21
.venv/bin/python -u -m house.run_100_rooms --agent codex --model gpt-6.2-sol --effort medium \
  --cost --house 2 --chain 22
.venv/bin/python -u -m house.run_100_rooms --agent codex --model gpt-6.2-sol --effort medium \
  --cost --house 3 --chain 23
.venv/bin/python -u -m house.run_100_rooms --agent codex --model gpt-6.2-sol --effort medium \
  --cost --house 4 --chain 24 2>&1 | tee -a runs_100_rooms_cost/gpt62sol-medium-h4-c24.log
.venv/bin/python -u -m house.run_100_rooms --agent codex --model gpt-6.2-astra --effort medium \
  --cost --house 1 --chain 25
```

The DeepSeek models use the standalone DeepSeek adapter at low thinking. It posts the house prompt directly to
DeepSeek's Anthropic-compatible API with thinking enabled at low effort, and its records carry
`agent_cli: deepseek-api` and `effort: low`. It uses `DEEPSEEK_API_KEY` (or `ANTHROPIC_AUTH_TOKEN`) and
`DEEPSEEK_BASE_URL` (or `ANTHROPIC_BASE_URL`, default `https://api.deepseek.com/anthropic`). `--model` picks the
model, `deepseek-flash` by default; the adapter prices each call from that model's published table and the time of
day. The hallway run and the reorganising run each have DeepSeek flash chains 5 and 7, on seed houses 1 and 3:

```
.venv/bin/python -m house.run_100_rooms --agent deepseek --effort low --house 1 --chain 5
.venv/bin/python -m house.run_100_rooms --runs runs_100_rooms_refactor --refactor \
  --agent deepseek --effort low --house 1 --chain 5
```

The reorganising run also has one DeepSeek V4 Pro chain, 17 on seed house 1:

```
.venv/bin/python -m house.run_100_rooms --runs runs_100_rooms_refactor --refactor \
  --agent deepseek --model deepseek-v4-pro --effort low --house 1 --chain 17
```

That chain was stopped four times by calls that failed all three tries. Each time the three failed records were
deleted and the chain resumed from that call. The deleted tries are not in the data, and run ids are reused, so the
report identifies them by call and cost. The chain was paused across DeepSeek's peak-pricing windows (01:00-04:00 and
06:00-10:00 UTC, Monday to Friday), which the adapter's prices account for.

The Opus 5.5 chains run through Claude Code at medium effort: chain 9 on seed house 1 in the hallway, reorganising,
cost and cost-only runs, and chain 10 on seed house 2 in the hallway run:

```
.venv/bin/python -m house.run_100_rooms --runs runs_100_rooms --model opus55 --effort medium --house 1 --chain 9
.venv/bin/python -m house.run_100_rooms --runs runs_100_rooms_refactor --refactor --model opus55 --effort medium --house 1 --chain 9
.venv/bin/python -m house.run_100_rooms --refactor --cost --model opus55 --effort medium --house 1 --chain 9
.venv/bin/python -m house.run_100_rooms --runs runs_100_rooms_cost --cost --model opus55 --effort medium --house 1 --chain 9
```

House 2 in the hallway run takes chain 10. A second Opus 5.5 chain on seed house 1 in the cost and reorganise run
(run 4) takes chain 17, one-room steps only, once at medium and once at high effort:

```
.venv/bin/python -u -m house.run_100_rooms --refactor --cost --model opus55 --effort medium --house 1 --chain 17 --steps-only
.venv/bin/python -u -m house.run_100_rooms --refactor --cost --model opus55 --effort high --house 1 --chain 17 --steps-only
```

Opus 5.5 on seed house 3 in the cost and reorganise run (run 4) takes chain 11:

```
.venv/bin/python -u -m house.run_100_rooms --refactor --cost --model opus55 --effort medium --house 3 --chain 11 \
  2>&1 | tee -a runs_100_rooms_refactor_cost/opus55-medium-h3-c11.log
```

The Fable 5.2 chains run the same way: chain 13 on seed house 1 in the hallway, reorganising, cost and cost-only runs,
chain 17 as a second chain on seed house 1 in the hallway run, and chain 14 on seed house 2 in the hallway run:

```
.venv/bin/python -m house.run_100_rooms --runs runs_100_rooms --model fable52 --effort medium --house 1 --chain 13
.venv/bin/python -m house.run_100_rooms --runs runs_100_rooms --model fable52 --effort medium --house 1 --chain 17
.venv/bin/python -m house.run_100_rooms --runs runs_100_rooms --model fable52 --effort medium --house 2 --chain 14
.venv/bin/python -m house.run_100_rooms --runs runs_100_rooms_refactor --refactor --model fable52 --effort medium --house 1 --chain 13
.venv/bin/python -m house.run_100_rooms --runs runs_100_rooms_refactor_cost --refactor --cost --model fable52 --effort medium --house 1 --chain 13
.venv/bin/python -m house.run_100_rooms --runs runs_100_rooms_cost --cost --model fable52 --effort medium --house 1 --chain 13
```

In the cost run, Fable's chain 13 stopped three times on a step whose three tries were all scripts wrapped in a code
fence (steps 6, 16 and 17). Each time the three failed records were deleted and the chain was resumed from that step;
the report says so in its failed tries of run 4.

### Trying the settings without model calls

Before spending calls on a chain, run it with a fake `ask` that returns a canned `Reply`, as the tests do: call
`run_next_chain` with a scratch `runs_dir` and `seed_dir` pointing at the real seed houses, and the same model,
effort and agent settings the real chain would use. The prompt, label, version check and retry rules are then the
ones the real run uses, and no saved record is touched. The tests set the 15×15 grid first, as a run does. A
cut-off reply ends the chain after six tries, enough to see the labels and the prompt. What the dry run cannot show
is whether the model accepts the settings or what a call costs. `tests/test_run_100_rooms.py` has the working
example.

## Running by hand

The same chain can be run with any agent, one step at a time, in the order A to J:

```
.venv/bin/python -m house.experiment --runs runs_new prompt --chain 1 --step B              # paste into a fresh agent
.venv/bin/python -m house.experiment --runs runs_new send   --chain 1 --step B reply.txt    # its reply, unedited
```

`send` puts the right starting house on the server, sends the script with the request it answers (so the server can
check the requested rooms) and prints the outcome. On `valid.` go to the next step; on `script REJECTED` or
`house INVALID` run the same step again with a fresh agent. Add `--model`, `--effort` and `--hallways` to both
commands as needed. Records made by hand have no token usage.

## The runs in the report

Every 5×5 run used Claude Sonnet 5.5 in six chains. Its analysis plan was written before its first agent call and has not
been changed since.

| Run | Settings | Code | Analysis plan | Data |
|---|---|---|---|---|
| 1. First run | hallways, nothing costs, medium effort | `0f79745` | `paper/ANALYSIS_PLAN.md` | `runs/` |
| 2. No hallways | no hallways, nothing costs, medium effort | `dd9ab04` | `paper/ANALYSIS_PLAN_no_hallways.md` | `runs_no_hallways/` |
| 3. Low effort | no hallways, nothing costs, low effort | `dd9ab04` | `paper/ANALYSIS_PLAN_no_hallways_low.md` | `runs_no_hallways_low/` |
| 4. Cost without hallways | no hallways, every change has a price, medium effort | `25e3cef` | `paper/ANALYSIS_PLAN_cost.md` | `runs_cost/` |
| 5. Cost with hallways, run twice | hallways, every change has a price, medium effort | `25e3cef` | `paper/ANALYSIS_PLAN_cost_hallways.md` | `runs_cost_hallways/`, `runs_cost_hallways_2/` |

The cost runs used the code at `25e3cef`; the code on `main` has changed since. The report's Reproducibility section gives the commands to repeat
each run at its commit.

## Results

```
.venv/bin/python -m house.experiment --runs runs_new report    # one data folder
.venv/bin/python paper/build_report.py                         # REPORT.md, from the 5×5 data folders
```

`report` prints, per chain and averaged over chains, the tries and the four scores of every step with the cost of
its script, the token usage, and drawings of A, H, I and J side by side.

`paper/build_report.py` fills `paper/REPORT.template.md` with numbers, tables and drawings computed from the saved
records, following the analysis plans. Every number in `REPORT.md` comes from there; edit the template, not the
report.

## Other tools

```
.venv/bin/python -m house.prompt "add: bathroom"                       # the prompt for the server's current layout
.venv/bin/python -m house.prompt "build: living room, kitchen, bedroom x2, bathroom" --empty
.venv/bin/python -m house.render examples/example_house.txt examples/chain_house.txt   # drawings side by side
curl localhost:8000/layout                                             # the server's current layout
curl -X PUT --data-binary @house.txt localhost:8000/layout             # load a layout (an empty body resets)
curl --data-binary @script.txt "localhost:8000/script?label=test"      # send a script
```
