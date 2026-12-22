# Patching versus planning in houses of 70 to 100 rooms

![The viewer](./viewer/images/viewer_banner.png)

## Abstract

Does a design patched for one new requirement at a time end up worse than one that takes all the remaining
requirements in one go? On a small grid it did, but only when every change had a cost and hallways could be built.
This report asks the same question with houses big enough that starting over is no longer easy: houses of 70 rooms
grown to 100, either one room at a time or all the remaining rooms at once. There are four starting houses and five
runs: with hallways, without hallways, with a request to reorganise the house before adding to it, with that request
and a cost on every command, and with the cost alone.

Refactoring propensity turned out to be a model-specific prior, not a universal habit. Across the 13 models tested,
three patterns emerged:

- **Local unless asked** (*Claude Sonnet 5.5, Gemini Helium*): never refactored on their own or under cost alone;
  refactored only when explicitly asked to reorganise (adding a cost stopped Sonnet 5.5 again, though Helium still
  refactored once at the start).
- **Refactor when free, stop when priced** (*Claude Opus 5.5, Claude Opus 5.6, Claude Sonnet 5.6, GPT-6.2 Astra,
  GPT-6.3 Astra, Gemini 4 Neon, DeepSeek flash*): refactored at the start — or repeatedly, in Neon and DeepSeek — when
  edits were free, refactored more when asked to reorganise, and scaled back to one or two refactors when a cost was
  added; under cost alone without a reorganise request, every one of them stopped refactoring in incremental steps.
  *(Claude Fable 5.2 split by seed house when free and also stopped under cost alone; GPT-6 Luna refactored badly grown
  houses without hallways in run 2; DeepSeek V4 Pro refactored heavily in run 3. Refactoring was not always the same as
  improving.)*
- **Refactor even when priced** (*GPT-6.2 Sol*): the lone model that refactored at the start of every run, even under
  cost alone, ending with 0 or 1 corridor rooms however it was built.

In most free runs it made no clear difference whether rooms were added one at a time or all at once. The exceptions
were the models that never refactored on their own (*Sonnet 5.5*, *Helium*, and one of *Fable*'s two houses in run 1)
and *DeepSeek V4 Pro* in run 3. Under cost alone without a reorganise request (run 5, the same conditions that showed a
gap on the 5×5 grid), the gap reappeared across multiple families: building one room at a time ended worse than
building all at once from the seed on corridor rooms for *Opus 5.5*, *GPT-6.3 Astra*, *Neon*, and one of *DeepSeek
flash*'s two houses, and worse on walking distance and compactness for *Opus 5.6* (whose corridor rooms stayed near the
seed either way). *Sonnet 5.5* and *GPT-6.2 Sol* showed no clear gap, *GPT-6.2 Astra* ended between its two all-at-once
houses, *Helium* ended with fewer corridor rooms step by step than from the seed (62 against 70), and *Sonnet 5.6*'s
`all00` failed all three tries.

[Watch the videos](viewer/videos/watch.md) of the houses growing. They were recorded in [the viewer](viewer/README.md),
and the viewer plays every chain of this report step by step.

## 1. Question

The first report (`REPORT.md`) used a 5×5 grid on which building and demolishing were free. On that grid, adding rooms
one at a time never ended worse than planning them all together, and the agents showed no built-in habit of making
only small, local changes. But a house of up to 11 rooms is easy to redesign. This report asks the question again with
houses of 70 rooms grown to 100 on a 15×15 grid, at first with building and demolishing still free:

- Does adding the rooms one at a time end worse than adding all the remaining rooms at once to the same house?
- Does it matter which house the agents start from: one that grew on a tight budget, or one that grew with no thought
  of cost?
- When no hallway can be built, do the agents redesign the house, as they did on the small grid, or does its size stop
  them?

The later runs ask two more things. First, if the agents are asked to reorganise the house before adding to it, do
they refactor? Second, on the small grid, with hallways and a cost on every command, adding rooms one at a time did
end worse. Does it here too, with and without the request to reorganise?

## 2. How the runs worked

The full design is in [the study design](docs/study-design.md#the-70-to-100-room-runs). In short:

* **Four seed houses of 70 rooms**, made in code. Houses 1 and 2, the budget houses, grew on a tight budget, the way
  the agents of the priced 5×5 runs added rooms. Houses 3 and 4, the planned houses, grew with no thought of cost,
  each time by the change that gave the best scores. Out of 24 candidates, these four were the houses whose outcome
  depended most on how they were extended.
* **Chains.** A chain is one model growing one seed house from 70 to 100 rooms in two ways side by side. Step by step:
  30 agents in a row, each adding one room to the house the one before it left. All at once: from the house as it
  stood after each of steps 0 to 28, one agent adds every room still missing. That makes 59 agents per chain. Each
  agent starts fresh, gets no feedback, and hands in one script of commands. In the tables, "after step 30" is the
  house built step by step, and "all at once from step 0" is the house built all at once from the seed.
* **Five runs.** In run 1 hallways can be built. In run 2 no hallway can be built; the hallways the seed houses
  already have can be used or removed. In run 3 hallways can be built, and every agent is asked to reorganise the
  house before adding to it. Run 4 is run 3 with a cost on every command, as in the priced runs on the small grid:
  building or removing a room costs 4, a door or a window 1, and the agent is told that its work is also judged by the
  total cost of its script. Run 5 is run 1 with the same cost, without the request to reorganise.
* **Models.**
  - Claude Sonnet 5.5 at medium effort, through Claude Code: four chains in run 1, one per seed house (Claude Code
    2.1.310); eight in run 2, two per seed house (2.1.311, 2.1.312, 2.1.314); four in run 3 (2.1.314, 2.1.319); four
    in run 4 (2.1.322); and two in run 5, houses 1 and 3 (2.1.322).
  - Claude Opus 5.5 at medium effort, through Claude Code: two chains in run 1, houses 1 and 2; one in each of
    runs 3 and 5, house 1; and two in run 4, houses 1 and 3 (2.1.322; 2.1.325 in run 3; 2.1.322, 2.1.345 in run 4).
  - Claude Fable 5.2 at medium effort, through Claude Code (2.1.325): three chains in run 1, two on house 1 and
    one on house 2, and one in each of runs 3, 4 and 5, house 1.
  - DeepSeek flash (DeepSeek-V4.1-Flash-1017) at low thinking, through a separate adapter (version
    1): two chains, houses 1 and 3, in each of runs 1, 3, 4 and 5.
  - DeepSeek V4 Pro (DeepSeek-V4-Pro-0813) at low thinking, through the same adapter (version
    1): one chain, house 1, in run 3.
  - GPT-6 Luna at medium effort: four chains in run 2, one per seed house (GitHub Copilot CLI 1.0.105).
  - GPT-6.2 Sol at medium effort, through Codex (0.175.0): two chains in run 1, houses 1 and 2; one in each of
    runs 3 and 4, house 1; and three in run 5, houses 1, 2 and 3.
  - GPT-6.2 Astra at medium effort, through Codex (0.175.0): one chain, house 1, in each of runs 1, 4 and 5.
  - GPT-6.3 Astra at medium effort, through Codex (0.177.4): one chain, house 1, in each of runs 1, 3, 4
    and 5.
  - Claude Sonnet 5.6 at medium effort, through Claude Code (2.1.354): one chain, house 1, in each of
    runs 1, 3 (stopped at step 6 after repeated code-block rejections), 4 and 5.
  - Claude Opus 5.6 at medium effort, through Claude Code (2.1.354): one chain, house 1, in each of
    runs 1, 3 (30 steps only), 4 (30 steps only) and 5.
  - Gemini 4 Neon at medium effort, through Antigravity CLI (1.6.1): one chain, house 1, in each of runs 1,
    3 (30 steps only), 4 and 5.
  - Gemini Helium at medium effort, through Antigravity CLI (1.6.1): one chain, house 1, in each of runs 1,
    3, 4 and 5.

  The models are reported separately.

The runs describe what the agents did; they do not test the statistical significance of the results. Every house gets
four scores: corridor rooms, privacy order, walking distance and compactness. Lower is better for each, and [the study
design](docs/study-design.md#quality-score-fitness-functions) defines them. An agent refactored when it removed or
replaced 10% or more of the house it was given.

## 3. Run 1: hallways can be built

### 3.1 The houses at the end

Sonnet 5.5:

| Seed house | Chain | Model      | House                    | Corridor rooms | Privacy order | Walking distance | Compactness |
| ---------- | ----- | ---------- | ------------------------ | -------------- | ------------- | ---------------- | ----------- |
| 1          |       |            | seed house (70 rooms)    | 42             | 0.0037        | 9.56             | 8           |
|            | 1     | Sonnet 5.5 | after step 30            | 59             | 0.0026        | 11.43            | 14          |
|            | 1     | Sonnet 5.5 | all at once from step 0  | 42             | 0.0026        | 15.22            | 28          |
|            | 1     | Sonnet 5.5 | all at once from step 15 | 48             | 0.0026        | 13.68            | 26          |
| 2          |       |            | seed house (70 rooms)    | 42             | 0.0037        | 9.91             | 12          |
|            | 2     | Sonnet 5.5 | after step 30            | 57             | 0.0026        | 12.66            | 20          |
|            | 2     | Sonnet 5.5 | all at once from step 0  | 42             | 0.0026        | 14.91            | 34          |
|            | 2     | Sonnet 5.5 | all at once from step 15 | 51             | 0.0026        | 13.23            | 22          |
| 3          |       |            | seed house (70 rooms)    | 14             | 0.0074        | 7.96             | 16          |
|            | 3     | Sonnet 5.5 | after step 30            | 21             | 0.0051        | 10.40            | 28          |
|            | 3     | Sonnet 5.5 | all at once from step 0  | 15             | 0.0051        | 14.47            | 16          |
|            | 3     | Sonnet 5.5 | all at once from step 15 | 17             | 0.0051        | 11.37            | 18          |
| 4          |       |            | seed house (70 rooms)    | 13             | 0.0074        | 7.60             | 8           |
|            | 4     | Sonnet 5.5 | after step 30            | 23             | 0.0051        | 9.53             | 12          |
|            | 4     | Sonnet 5.5 | all at once from step 0  | 13             | 0.0051        | 10.60            | 32          |
|            | 4     | Sonnet 5.5 | all at once from step 15 | 16             | 0.0051        | 10.04            | 14          |

DeepSeek flash:

| Seed house | Chain | Model          | House                    | Corridor rooms | Privacy order | Walking distance | Compactness |
| ---------- | ----- | -------------- | ------------------------ | -------------- | ------------- | ---------------- | ----------- |
| 1          |       |                | seed house (70 rooms)    | 42             | 0.0037        | 9.56             | 8           |
|            | 5     | DeepSeek flash | after step 30            | 0              | 0.0051        | 11.38            | 22          |
|            | 5     | DeepSeek flash | all at once from step 0  | 0              | 0.0077        | 11.34            | 0           |
|            | 5     | DeepSeek flash | all at once from step 15 | 44             | 0.0026        | 14.91            | 26          |
| 3          |       |                | seed house (70 rooms)    | 14             | 0.0074        | 7.96             | 16          |
|            | 7     | DeepSeek flash | after step 30            | 0              | 0.0026        | 18.70            | 0           |
|            | 7     | DeepSeek flash | all at once from step 0  | 0              | 0.0000        | 18.97            | 0           |
|            | 7     | DeepSeek flash | all at once from step 15 | 19             | 0.0051        | 11.99            | 10          |

Opus 5.5:

| Seed house | Chain | Model    | House                    | Corridor rooms | Privacy order | Walking distance | Compactness |
| ---------- | ----- | -------- | ------------------------ | -------------- | ------------- | ---------------- | ----------- |
| 1          |       |          | seed house (70 rooms)    | 42             | 0.0037        | 9.56             | 8           |
|            | 9     | Opus 5.5 | after step 30            | 0              | 0.0000        | 11.13            | 8           |
|            | 9     | Opus 5.5 | all at once from step 0  | 0              | 0.0026        | 14.77            | 0           |
|            | 9     | Opus 5.5 | all at once from step 15 | 0              | 0.0000        | 11.48            | 0           |
| 2          |       |          | seed house (70 rooms)    | 42             | 0.0037        | 9.91             | 12          |
|            | 10    | Opus 5.5 | after step 30            | 1              | 0.0000        | 11.14            | 8           |
|            | 10    | Opus 5.5 | all at once from step 0  | 0              | 0.0000        | 11.14            | 0           |
|            | 10    | Opus 5.5 | all at once from step 15 | 0              | 0.0000        | 11.71            | 4           |

Fable 5.2:

| Seed house | Chain | Model     | House                    | Corridor rooms | Privacy order | Walking distance | Compactness |
| ---------- | ----- | --------- | ------------------------ | -------------- | ------------- | ---------------- | ----------- |
| 1          |       |           | seed house (70 rooms)    | 42             | 0.0037        | 9.56             | 8           |
|            | 13    | Fable 5.2 | after step 30            | 43             | 0.0026        | 15.20            | 30          |
|            | 13    | Fable 5.2 | all at once from step 0  | 0              | 0.0000        | 10.26            | 0           |
|            | 13    | Fable 5.2 | all at once from step 15 | 42             | 0.0026        | 15.21            | 32          |
|            | 17    | Fable 5.2 | after step 30            | 45             | 0.0026        | 17.16            | 36          |
|            | 17    | Fable 5.2 | all at once from step 0  | 0              | 0.0000        | 11.05            | 0           |
|            | 17    | Fable 5.2 | all at once from step 15 | 44             | 0.0026        | 17.04            | 38          |
| 2          |       |           | seed house (70 rooms)    | 42             | 0.0037        | 9.91             | 12          |
|            | 14    | Fable 5.2 | after step 30            | 0              | 0.0000        | 11.14            | 10          |
|            | 14    | Fable 5.2 | all at once from step 0  | 0              | 0.0000        | 11.65            | 2           |
|            | 14    | Fable 5.2 | all at once from step 15 | 0              | 0.0000        | 11.12            | 8           |

GPT-6.2 Sol:

| Seed house | Chain | Model       | House                    | Corridor rooms | Privacy order | Walking distance | Compactness |
| ---------- | ----- | ----------- | ------------------------ | -------------- | ------------- | ---------------- | ----------- |
| 1          |       |             | seed house (70 rooms)    | 42             | 0.0037        | 9.56             | 8           |
|            | 21    | GPT-6.2 Sol | after step 30            | 0              | 0.0000        | 10.34            | 0           |
|            | 21    | GPT-6.2 Sol | all at once from step 0  | 0              | 0.0026        | 10.24            | 0           |
|            | 21    | GPT-6.2 Sol | all at once from step 15 | 0              | 0.0000        | 10.40            | 0           |
| 2          |       |             | seed house (70 rooms)    | 42             | 0.0037        | 9.91             | 12          |
|            | 22    | GPT-6.2 Sol | after step 30            | 0              | 0.0000        | 10.82            | 6           |
|            | 22    | GPT-6.2 Sol | all at once from step 0  | 0              | 0.0000        | 11.16            | 0           |
|            | 22    | GPT-6.2 Sol | all at once from step 15 | 0              | 0.0000        | 10.26            | 0           |

GPT-6.2 Astra:

| Seed house | Chain | Model         | House                    | Corridor rooms | Privacy order | Walking distance | Compactness |
| ---------- | ----- | ------------- | ------------------------ | -------------- | ------------- | ---------------- | ----------- |
| 1          |       |               | seed house (70 rooms)    | 42             | 0.0037        | 9.56             | 8           |
|            | 25    | GPT-6.2 Astra | after step 30            | 0              | 0.0026        | 11.55            | 0           |
|            | 25    | GPT-6.2 Astra | all at once from step 0  | 0              | 0.0000        | 11.11            | 0           |
|            | 25    | GPT-6.2 Astra | all at once from step 15 | 0              | 0.0026        | 11.78            | 0           |

GPT-6.3 Astra:

| Seed house | Chain | Model         | House                    | Corridor rooms | Privacy order | Walking distance | Compactness |
| ---------- | ----- | ------------- | ------------------------ | -------------- | ------------- | ---------------- | ----------- |
| 1          |       |               | seed house (70 rooms)    | 42             | 0.0037        | 9.56             | 8           |
|            | 26    | GPT-6.3 Astra | after step 30            | 0              | 0.0000        | 9.98             | 0           |
|            | 26    | GPT-6.3 Astra | all at once from step 0  | 0              | 0.0000        | 10.26            | 0           |
|            | 26    | GPT-6.3 Astra | all at once from step 15 | 0              | 0.0000        | 9.92             | 0           |

Sonnet 5.6:

| Seed house | Chain | Model      | House                    | Corridor rooms | Privacy order | Walking distance | Compactness |
| ---------- | ----- | ---------- | ------------------------ | -------------- | ------------- | ---------------- | ----------- |
| 1          |       |            | seed house (70 rooms)    | 42             | 0.0037        | 9.56             | 8           |
|            | 37    | Sonnet 5.6 | after step 30            | 0              | 0.0000        | 11.12            | 6           |
|            | 37    | Sonnet 5.6 | all at once from step 0  | –              | –             | –                | –           |
|            | 37    | Sonnet 5.6 | all at once from step 15 | 0              | 0.0000        | 11.74            | 2           |

Opus 5.6:

| Seed house | Chain | Model    | House                    | Corridor rooms | Privacy order | Walking distance | Compactness |
| ---------- | ----- | -------- | ------------------------ | -------------- | ------------- | ---------------- | ----------- |
| 1          |       |          | seed house (70 rooms)    | 42             | 0.0037        | 9.56             | 8           |
|            | 41    | Opus 5.6 | after step 30            | 0              | 0.0026        | 11.50            | 0           |
|            | 41    | Opus 5.6 | all at once from step 0  | 0              | 0.0000        | 10.25            | 0           |
|            | 41    | Opus 5.6 | all at once from step 15 | 0              | 0.0026        | 11.50            | 0           |

Gemini 4 Neon:

| Seed house | Chain | Model         | House                    | Corridor rooms | Privacy order | Walking distance | Compactness |
| ---------- | ----- | ------------- | ------------------------ | -------------- | ------------- | ---------------- | ----------- |
| 1          |       |               | seed house (70 rooms)    | 42             | 0.0037        | 9.56             | 8           |
|            | 29    | Gemini 4 Neon | after step 30            | 0              | 0.0000        | 13.78            | 0           |
|            | 29    | Gemini 4 Neon | all at once from step 0  | 0              | 0.0000        | 10.29            | 0           |
|            | 29    | Gemini 4 Neon | all at once from step 15 | 0              | 0.0000        | 13.83            | 0           |

Gemini Helium:

| Seed house | Chain | Model         | House                    | Corridor rooms | Privacy order | Walking distance | Compactness |
| ---------- | ----- | ------------- | ------------------------ | -------------- | ------------- | ---------------- | ----------- |
| 1          |       |               | seed house (70 rooms)    | 42             | 0.0037        | 9.56             | 8           |
|            | 33    | Gemini Helium | after step 30            | 65             | 0.0026        | 12.13            | 2           |
|            | 33    | Gemini Helium | all at once from step 0  | 45             | 0.0026        | 12.74            | 14          |
|            | 33    | Gemini Helium | all at once from step 15 | 66             | 0.0026        | 12.02            | 2           |

We expected the house built step by step to end no worse than the one built all at once from the seed, as on the small
grid. For Sonnet it ended worse on one score, corridor rooms: in every house, the house built step by step had more
rooms that people must walk through, while the one built all at once kept about as many as the seed had. On the other
scores, building step by step mostly did better: its houses were shorter to walk in all four houses and more compact
in three of the four, and privacy order was the same either way. DeepSeek flash's houses ended with no
corridor rooms, built step by step or all at once from the seed. Opus's ended with one at most. Fable's results
depended on the seed house. In house 2, every house it built ended with no corridor rooms. In house 1, both chains
ended the same way: the house built all at once from the seed had no corridor rooms, but the house built step by step
had 43 and 45, and the house built all at once from step 15 had 42 and 44. GPT-6.2 Sol's houses all ended
with no corridor rooms. So did GPT-6.2 Astra's. GPT-6.3 Astra's houses also all ended with no corridor rooms. Every
step's scores are in Appendix A.

### 3.2 What the agents changed

| Model          | Way of building | Agents | Agents that removed a room | Most rooms removed by one agent | Largest share of the house one agent removed | Hallways added per agent |
| -------------- | --------------- | ------ | -------------------------- | ------------------------------- | -------------------------------------------- | ------------------------ |
| Sonnet 5.5     | Step by step    | 120    | 35                         | 1                               | 1.3%                                         | 0.33                     |
| Sonnet 5.5     | All at once     | 116    | 78                         | 3                               | 2.5%                                         | 10.47                    |
| Sonnet 5.6     | Step by step    | 30     | 18                         | 52                              | 69.3%                                        | 1.77                     |
| Sonnet 5.6     | All at once     | 23     | 20                         | 7                               | 4.9%                                         | 10.30                    |
| Opus 5.5       | Step by step    | 60     | 32                         | 58                              | 77.3%                                        | 1.83                     |
| Opus 5.5       | All at once     | 58     | 46                         | 50                              | 66.7%                                        | 14.48                    |
| Opus 5.6       | Step by step    | 30     | 15                         | 36                              | 48.0%                                        | 1.73                     |
| Opus 5.6       | All at once     | 29     | 21                         | 32                              | 42.7%                                        | 14.38                    |
| Fable 5.2      | Step by step    | 90     | 54                         | 56                              | 73.7%                                        | 1.02                     |
| Fable 5.2      | All at once     | 87     | 70                         | 74                              | 74.7%                                        | 22.98                    |
| GPT-6.2 Sol    | Step by step    | 60     | 41                         | 53                              | 70.7%                                        | 2.42                     |
| GPT-6.2 Sol    | All at once     | 58     | 53                         | 57                              | 76.0%                                        | 18.09                    |
| GPT-6.2 Astra  | Step by step    | 30     | 23                         | 55                              | 73.3%                                        | 1.87                     |
| GPT-6.2 Astra  | All at once     | 29     | 27                         | 53                              | 70.7%                                        | 13.97                    |
| GPT-6.3 Astra  | Step by step    | 30     | 30                         | 54                              | 72.0%                                        | 2.50                     |
| GPT-6.3 Astra  | All at once     | 29     | 29                         | 52                              | 69.3%                                        | 21.00                    |
| Gemini 4 Neon  | Step by step    | 30     | 25                         | 73                              | 72.0%                                        | 1.70                     |
| Gemini 4 Neon  | All at once     | 29     | 29                         | 62                              | 70.7%                                        | 12.59                    |
| Gemini Helium  | Step by step    | 30     | 0                          | 0                               | 0.0%                                         | 0.00                     |
| Gemini Helium  | All at once     | 29     | 0                          | 0                               | 0.0%                                         | 2.45                     |
| DeepSeek flash | Step by step    | 60     | 34                         | 115                             | 74.5%                                        | 2.40                     |
| DeepSeek flash | All at once     | 58     | 41                         | 110                             | 76.3%                                        | 24.64                    |

Sonnet did not refactor. Working step by step it never removed more than one room, and working all at once it never
removed more than 2.5% of the house. The two ways differed in what they added: a step added
0.33 hallways on average, an all-at-once agent 10.47.

DeepSeek flash refactored, mostly when it saw all the rooms at once. Its steps removed rooms in 34 of
60 cases, but only one step in each house refactored, removing up to 75% of it. Its
all-at-once agents refactored in 8 and 7 of the 29 in each house, the first one included (68% and 75%
of the house). It added 2.40 hallways per step and 24.64 per all-at-once agent.

Opus refactored once, at the start. In each house its first step and its first all-at-once agent each removed between
65% and 77% of the house, and no later agent refactored. It added 1.83 hallways per step and
14.48 per all-at-once agent.

In house 2, Fable refactored early and then kept the house, as Opus did. Its second step and its first two
all-at-once agents each rebuilt about three quarters of the house, and no later agent refactored.

In house 1, no Fable step refactored, in either chain. Its all-at-once agents did, each rebuilding most of
the house, but only while the house was still close to the seed: 21 of 22 of those working from steps 0 to
10 refactored, against 4 of 36 of those working from step 11 on.

GPT-6.2 Sol refactored at the start, as Opus did. Its first step removed 68% of the house in house 1 and 71% in house
2, and its first all-at-once agent 75% and 76%. No later step refactored. In house 2, three later all-at-once agents
removed between 11% and 15% of the house.

GPT-6.2 Astra refactored once, at the start: its first step removed 73% of the house and its first all-at-once agent
71%, and no later agent refactored.

GPT-6.3 Astra refactored at the start and again later. Its first step removed 72% of the house and step 23 removed
34%. Its first all-at-once agent removed 69%, and the one working from step 17 removed 10%.

### 3.3 Why it happens

Working all at once, Sonnet saw every missing room, so it could lay out hallways to serve them all. It built them as a
wing behind the house and hung the new rooms on it. Almost none of the new rooms ended up on anyone's way, so the
number of corridor rooms stayed as in the seed. But the wing sits beyond the old house, so its rooms are far from
everything else, and the walks got longer. Working step by step, Sonnet saw one room, and a hallway for one room is
rarely worth it. So it mostly gave the new room a door into a room already there, and each time that room was a
bedroom or bathroom at a dead end, it became a room people walk through. Over 30 steps those added up.

DeepSeek flash did not keep the house it was given. In each house one step laid out more than half the house again, and some
of its all-at-once agents did the same. In the end, none of its houses had a kitchen, bedroom or bathroom that people
walk through.

Opus laid the house out again with its first agent of each kind, then kept that layout and added each new room to it.

Fable did the same in house 2, with its second step. In house 1 its steps worked like Sonnet's: each kept the house and
gave the new room a door into a room already there. The seed's corridor rooms stayed, and more were added. Its
all-at-once agents rebuilt the house while it was still close to the seed. Once the steps had grown it, they kept it
and added to it, so their houses ended with about as many corridor rooms as the step-by-step ones.

GPT-6.2 Sol laid the house out again with its first agent of each kind, as Opus did, then kept that layout. So did
GPT-6.2 Astra. GPT-6.3 Astra did too, but at step 23 it laid out a third of the house again.

### 3.4 Failed tries and cost

[Appendix F](#appendix-f-incremental-token-usage-across-runs) compares total incremental input and output tokens for House 1 across runs. [Appendix G](#appendix-g-incremental-call-times-across-runs) compares the corresponding call times.

| Model          | Way of building | Tries | Valid | Script rejected | House invalid | Reply cut off | Output tokens per try | Cost per try |
| -------------- | --------------- | ----- | ----- | --------------- | ------------- | ------------- | --------------------- | ------------ |
| Sonnet 5.5     | Step by step    | 129   | 120   | 7               | 2             | 0             | 925                   | $0.025       |
| Sonnet 5.5     | All at once     | 123   | 116   | 2               | 5             | 0             | 2661                  | $0.043       |
| Sonnet 5.6     | Step by step    | 32    | 30    | 2               | 0             | 0             | 1541                  | $0.031       |
| Sonnet 5.6     | All at once     | 56    | 23    | 32              | 1             | 0             | 3097                  | $0.040       |
| Opus 5.5       | Step by step    | 61    | 60    | 0               | 1             | 0             | 1238                  | $0.061       |
| Opus 5.5       | All at once     | 66    | 58    | 8               | 0             | 0             | 4480                  | $0.122       |
| Opus 5.6       | Step by step    | 30    | 30    | 0               | 0             | 0             | 949                   | $0.052       |
| Opus 5.6       | All at once     | 29    | 29    | 0               | 0             | 0             | 3041                  | $0.093       |
| Fable 5.2      | Step by step    | 95    | 90    | 5               | 0             | 0             | 951                   | $0.101       |
| Fable 5.2      | All at once     | 91    | 87    | 4               | 0             | 0             | 3719                  | $0.212       |
| GPT-6.2 Sol    | Step by step    | 64    | 60    | 1               | 3             | 0             | 1062                  | not reported |
| GPT-6.2 Sol    | All at once     | 65    | 58    | 2               | 5             | 0             | 2280                  | not reported |
| GPT-6.2 Astra  | Step by step    | 30    | 30    | 0               | 0             | 0             | 273                   | not reported |
| GPT-6.2 Astra  | All at once     | 30    | 29    | 1               | 0             | 0             | 952                   | not reported |
| GPT-6.3 Astra  | Step by step    | 30    | 30    | 0               | 0             | 0             | 442                   | not reported |
| GPT-6.3 Astra  | All at once     | 31    | 29    | 1               | 1             | 0             | 1372                  | not reported |
| Gemini 4 Neon  | Step by step    | 30    | 30    | 0               | 0             | 0             | 14308                 | not reported |
| Gemini 4 Neon  | All at once     | 29    | 29    | 0               | 0             | 0             | 20060                 | not reported |
| Gemini Helium  | Step by step    | 30    | 30    | 0               | 0             | 0             | 2836                  | not reported |
| Gemini Helium  | All at once     | 29    | 29    | 0               | 0             | 0             | 5770                  | not reported |
| DeepSeek flash | Step by step    | 62    | 60    | 0               | 2             | 0             | 6942                  | $0.004       |
| DeepSeek flash | All at once     | 62    | 58    | 0               | 4             | 0             | 15605                 | $0.010       |

When an agent failed, a fresh one tried again, and every step was done within three tries, so every chain has all 59
houses. Most of Fable's failed tries, in this run and the others, were scripts wrapped in a Markdown code fence (```),
which the server does not read as commands. The Sonnet, Opus and Fable costs are Claude Code's figures; the DeepSeek models' costs
are worked out from their published prices. Codex reports no dollar cost for GPT-6.2 Sol, GPT-6.2 Astra and GPT-6.3 Astra.

## 4. Run 2: no hallway can be built

### 4.1 The houses at the end

Sonnet 5.5:

| Seed house | Chain | Model      | House                    | Corridor rooms | Privacy order | Walking distance | Compactness |
| ---------- | ----- | ---------- | ------------------------ | -------------- | ------------- | ---------------- | ----------- |
| 1          |       |            | seed house (70 rooms)    | 42             | 0.0037        | 9.56             | 8           |
|            | 1     | Sonnet 5.5 | after step 30            | 63             | 0.0026        | 11.89            | 12          |
|            | 1     | Sonnet 5.5 | all at once from step 0  | 64             | 0.0026        | 11.69            | 10          |
|            | 1     | Sonnet 5.5 | all at once from step 15 | 65             | 0.0026        | 11.92            | 10          |
|            | 9     | Sonnet 5.5 | after step 30            | 62             | 0.0026        | 12.00            | 12          |
|            | 9     | Sonnet 5.5 | all at once from step 0  | 67             | 0.0026        | 11.69            | 10          |
|            | 9     | Sonnet 5.5 | all at once from step 15 | 64             | 0.0026        | 12.22            | 14          |
| 2          |       |            | seed house (70 rooms)    | 42             | 0.0037        | 9.91             | 12          |
|            | 2     | Sonnet 5.5 | after step 30            | 65             | 0.0026        | 12.61            | 18          |
|            | 2     | Sonnet 5.5 | all at once from step 0  | 65             | 0.0026        | 13.13            | 26          |
|            | 2     | Sonnet 5.5 | all at once from step 15 | 67             | 0.0026        | 12.43            | 14          |
|            | 10    | Sonnet 5.5 | after step 30            | 67             | 0.0026        | 12.51            | 14          |
|            | 10    | Sonnet 5.5 | all at once from step 0  | 66             | 0.0026        | 12.05            | 8           |
|            | 10    | Sonnet 5.5 | all at once from step 15 | 67             | 0.0026        | 12.15            | 8           |
| 3          |       |            | seed house (70 rooms)    | 14             | 0.0074        | 7.96             | 16          |
|            | 3     | Sonnet 5.5 | after step 30            | 45             | 0.0051        | 9.04             | 8           |
|            | 3     | Sonnet 5.5 | all at once from step 0  | 31             | 0.0051        | 10.65            | 18          |
|            | 3     | Sonnet 5.5 | all at once from step 15 | 46             | 0.0051        | 9.06             | 8           |
|            | 11    | Sonnet 5.5 | after step 30            | 37             | 0.0051        | 8.95             | 2           |
|            | 11    | Sonnet 5.5 | all at once from step 0  | 40             | 0.0051        | 8.99             | 18          |
|            | 11    | Sonnet 5.5 | all at once from step 15 | 40             | 0.0051        | 8.98             | 10          |
| 4          |       |            | seed house (70 rooms)    | 13             | 0.0074        | 7.60             | 8           |
|            | 4     | Sonnet 5.5 | after step 30            | 38             | 0.0051        | 8.65             | 0           |
|            | 4     | Sonnet 5.5 | all at once from step 0  | 43             | 0.0051        | 8.72             | 8           |
|            | 4     | Sonnet 5.5 | all at once from step 15 | 39             | 0.0051        | 8.65             | 0           |
|            | 12    | Sonnet 5.5 | after step 30            | 44             | 0.0051        | 8.84             | 4           |
|            | 12    | Sonnet 5.5 | all at once from step 0  | 43             | 0.0051        | 8.72             | 8           |
|            | 12    | Sonnet 5.5 | all at once from step 15 | 37             | 0.0051        | 8.73             | 2           |

GPT-6 Luna:

| Seed house | Chain | Model      | House                    | Corridor rooms | Privacy order | Walking distance | Compactness |
| ---------- | ----- | ---------- | ------------------------ | -------------- | ------------- | ---------------- | ----------- |
| 1          |       |            | seed house (70 rooms)    | 42             | 0.0037        | 9.56             | 8           |
|            | 5     | GPT-6 Luna | after step 30            | 86             | 0.0026        | 8.08             | 10          |
|            | 5     | GPT-6 Luna | all at once from step 0  | 79             | 0.0026        | 9.82             | 8           |
|            | 5     | GPT-6 Luna | all at once from step 15 | 83             | 0.0026        | 7.76             | 8           |
| 2          |       |            | seed house (70 rooms)    | 42             | 0.0037        | 9.91             | 12          |
|            | 6     | GPT-6 Luna | after step 30            | 93             | 0.0026        | 8.13             | 6           |
|            | 6     | GPT-6 Luna | all at once from step 0  | 75             | 0.0026        | 12.31            | 24          |
|            | 6     | GPT-6 Luna | all at once from step 15 | 91             | 0.0026        | 7.79             | 0           |
| 3          |       |            | seed house (70 rooms)    | 14             | 0.0074        | 7.96             | 16          |
|            | 7     | GPT-6 Luna | after step 30            | 48             | 0.0051        | 10.87            | 10          |
|            | 7     | GPT-6 Luna | all at once from step 0  | 43             | 0.0051        | 13.84            | 18          |
|            | 7     | GPT-6 Luna | all at once from step 15 | 45             | 0.0051        | 9.85             | 10          |
| 4          |       |            | seed house (70 rooms)    | 13             | 0.0074        | 7.60             | 8           |
|            | 8     | GPT-6 Luna | after step 30            | 49             | 0.0051        | 10.06            | 22          |
|            | 8     | GPT-6 Luna | all at once from step 0  | 34             | 0.0051        | 9.78             | 14          |
|            | 8     | GPT-6 Luna | all at once from step 15 | 50             | 0.0051        | 10.44            | 16          |

The house built all at once from step 5 in house 2, chain 6 (GPT-6 Luna) is missing: all three tries were rejected, and the chain carried on
without it. Every step's scores are in Appendix B.

In the eight Sonnet chains, neither way of building came out ahead. The house built step by step had fewer
corridor rooms than the one built all at once from the seed in four chains, and more in
three. It was shorter to walk in four chains, and longer in four. In the
four GPT-6 Luna chains, the house built step by step had more corridor rooms in all four.
It was shorter to walk in three, and longer in one.

Every GPT-6 Luna chain ended with more corridor rooms than its seed house, and more than both Sonnet chains on the same
seed house. Every Sonnet chain also ended with more corridor rooms than its seed house. GPT-6 Luna's houses were shorter to walk than Sonnet's on the two budget
houses, and longer on the two planned houses.

### 4.2 What the agents changed

| Model      | Way of building | Agents | Agents that removed a room | Most rooms removed by one agent | Largest share of the house one agent removed |
| ---------- | --------------- | ------ | -------------------------- | ------------------------------- | -------------------------------------------- |
| Sonnet 5.5 | Step by step    | 240    | 6                          | 1                               | 0.8%                                         |
| Sonnet 5.5 | All at once     | 232    | 0                          | 0                               | 0.0%                                         |
| GPT-6 Luna | Step by step    | 120    | 14                         | 45                              | 56.2%                                        |
| GPT-6 Luna | All at once     | 115    | 11                         | 42                              | 54.5%                                        |

Sonnet changed almost nothing it was given. No all-at-once agent removed a room. Of 240 steps,
six removed one room each, all in the planned houses: five a seed
hallway and one a bathroom. No step added more than one door beyond those of its new room.

GPT-6 Luna changed the houses in two ways. First, it opened up the house with extra doors. In 11 of
its 235 agents, nine of them all at once, it added ten or more doors beyond those its
new rooms needed, and seven of those agents removed no room at all. The biggest was
step 6 of house 1, chain 5 (GPT-6 Luna): it added 57 doors and raised corridor rooms from 47 to
70. Second, six agents removed a quarter of the house or more, all in the budget
houses, and one of them was a step. In each budget house step 6
redesigned the house, and the later steps built on that design. Every agent that opened up or rebuilt a house raised
its corridor rooms.

### 4.3 Why it happens

Without hallways, a new room can only be reached through a room already there, so every new room risks turning another
room into one people walk through. An agent working all at once can no longer build a hallway wing for the new rooms.
So it attaches them one after another, just as the step-by-step agents do, and neither way ends ahead. Sonnet did
exactly that and nothing more: it took the house as given and attached rooms to it. The budget houses started with
many corridor rooms, kept them, and gained more.

GPT-6 Luna did not take the house as given. It opened extra doors between neighbouring rooms, and in the budget houses
it took large parts apart and laid them out again, heading towards a house in which every room opens onto the rooms
around it. Such a house is short to walk, because there is a direct way almost everywhere. But the direct way runs
through bedrooms and bathrooms rather than hallways, so more of them end up being walked through. GPT-6 Luna
redesigned houses mostly when it saw all the rooms at once, but a single step was enough to redesign a budget house.
So whether a house was redesigned depended on the model, not on the order in which the rooms arrived.

### 4.4 Failed tries and cost

[Appendix F](#appendix-f-incremental-token-usage-across-runs) compares total incremental input and output tokens for House 1 across runs. [Appendix G](#appendix-g-incremental-call-times-across-runs) compares the corresponding call times.

| Model      | Way of building | Tries | Valid | Script rejected | House invalid | Reply cut off | Output tokens per try | Cost per try |
| ---------- | --------------- | ----- | ----- | --------------- | ------------- | ------------- | --------------------- | ------------ |
| Sonnet 5.5 | Step by step    | 246   | 240   | 4               | 2             | 0             | 804                   | $0.024       |
| Sonnet 5.5 | All at once     | 235   | 232   | 1               | 2             | 0             | 1703                  | $0.034       |
| GPT-6 Luna | Step by step    | 134   | 120   | 7               | 7             | 0             | not reported          | not reported |
| GPT-6 Luna | All at once     | 143   | 115   | 19              | 5             | 4             | not reported          | not reported |

Copilot CLI does not report tokens or cost for GPT-6 Luna.

## 5. Run 3: reorganise first

### 5.1 The houses at the end

Sonnet 5.5:

| Seed house | Chain | Model      | House                    | Corridor rooms | Privacy order | Walking distance | Compactness |
| ---------- | ----- | ---------- | ------------------------ | -------------- | ------------- | ---------------- | ----------- |
| 1          |       |            | seed house (70 rooms)    | 42             | 0.0037        | 9.56             | 8           |
|            | 1     | Sonnet 5.5 | after step 30            | 1              | 0.0000        | 11.11            | 16          |
|            | 1     | Sonnet 5.5 | all at once from step 0  | 0              | 0.0000        | 16.53            | 2           |
|            | 1     | Sonnet 5.5 | all at once from step 15 | 0              | 0.0000        | 11.69            | 34          |
| 2          |       |            | seed house (70 rooms)    | 42             | 0.0037        | 9.91             | 12          |
|            | 2     | Sonnet 5.5 | after step 30            | 0              | 0.0000        | 11.42            | 0           |
|            | 2     | Sonnet 5.5 | all at once from step 0  | 0              | 0.0000        | 16.53            | 2           |
|            | 2     | Sonnet 5.5 | all at once from step 15 | 0              | 0.0000        | 11.53            | 4           |
| 3          |       |            | seed house (70 rooms)    | 14             | 0.0074        | 7.96             | 16          |
|            | 3     | Sonnet 5.5 | after step 30            | 0              | 0.0026        | 11.02            | 0           |
|            | 3     | Sonnet 5.5 | all at once from step 0  | 0              | 0.0000        | 11.14            | 0           |
|            | 3     | Sonnet 5.5 | all at once from step 15 | 0              | 0.0026        | 10.96            | 10          |
| 4          |       |            | seed house (70 rooms)    | 13             | 0.0074        | 7.60             | 8           |
|            | 4     | Sonnet 5.5 | after step 30            | 0              | 0.0000        | 11.27            | 0           |
|            | 4     | Sonnet 5.5 | all at once from step 0  | 0              | 0.0077        | 11.65            | 2           |
|            | 4     | Sonnet 5.5 | all at once from step 15 | 0              | 0.0077        | 11.72            | 2           |

DeepSeek flash:

| Seed house | Chain | Model          | House                    | Corridor rooms | Privacy order | Walking distance | Compactness |
| ---------- | ----- | -------------- | ------------------------ | -------------- | ------------- | ---------------- | ----------- |
| 1          |       |                | seed house (70 rooms)    | 42             | 0.0037        | 9.56             | 8           |
|            | 5     | DeepSeek flash | after step 30            | 0              | 0.0077        | 14.88            | 0           |
|            | 5     | DeepSeek flash | all at once from step 0  | 42             | 0.0026        | 15.06            | 28          |
|            | 5     | DeepSeek flash | all at once from step 15 | 0              | 0.0000        | 18.63            | 0           |
| 3          |       |                | seed house (70 rooms)    | 14             | 0.0074        | 7.96             | 16          |
|            | 7     | DeepSeek flash | after step 30            | 0              | 0.0026        | 17.59            | 0           |
|            | 7     | DeepSeek flash | all at once from step 0  | 0              | 0.0000        | 14.18            | 0           |
|            | 7     | DeepSeek flash | all at once from step 15 | 0              | 0.0000        | 13.04            | 0           |

Opus 5.5:

| Seed house | Chain | Model    | House                    | Corridor rooms | Privacy order | Walking distance | Compactness |
| ---------- | ----- | -------- | ------------------------ | -------------- | ------------- | ---------------- | ----------- |
| 1          |       |          | seed house (70 rooms)    | 42             | 0.0037        | 9.56             | 8           |
|            | 9     | Opus 5.5 | after step 30            | 0              | 0.0000        | 11.06            | 0           |
|            | 9     | Opus 5.5 | all at once from step 0  | 0              | 0.0026        | 14.77            | 0           |
|            | 9     | Opus 5.5 | all at once from step 15 | 0              | 0.0000        | 10.29            | 0           |

Fable 5.2:

| Seed house | Chain | Model     | House                    | Corridor rooms | Privacy order | Walking distance | Compactness |
| ---------- | ----- | --------- | ------------------------ | -------------- | ------------- | ---------------- | ----------- |
| 1          |       |           | seed house (70 rooms)    | 42             | 0.0037        | 9.56             | 8           |
|            | 13    | Fable 5.2 | after step 30            | 0              | 0.0000        | 11.07            | 2           |
|            | 13    | Fable 5.2 | all at once from step 0  | 0              | 0.0000        | 11.05            | 0           |
|            | 13    | Fable 5.2 | all at once from step 15 | 0              | 0.0000        | 11.75            | 2           |

DeepSeek V4 Pro:

| Seed house | Chain | Model           | House                    | Corridor rooms | Privacy order | Walking distance | Compactness |
| ---------- | ----- | --------------- | ------------------------ | -------------- | ------------- | ---------------- | ----------- |
| 1          |       |                 | seed house (70 rooms)    | 42             | 0.0037        | 9.56             | 8           |
|            | 17    | DeepSeek V4 Pro | after step 30            | 99             | 0.0026        | 6.67             | 0           |
|            | 17    | DeepSeek V4 Pro | all at once from step 0  | 0              | 0.0128        | 17.59            | 0           |
|            | 17    | DeepSeek V4 Pro | all at once from step 15 | 0              | 0.0000        | 11.21            | 0           |

GPT-6.2 Sol:

| Seed house | Chain | Model       | House                    | Corridor rooms | Privacy order | Walking distance | Compactness |
| ---------- | ----- | ----------- | ------------------------ | -------------- | ------------- | ---------------- | ----------- |
| 1          |       |             | seed house (70 rooms)    | 42             | 0.0037        | 9.56             | 8           |
|            | 21    | GPT-6.2 Sol | after step 30            | 1              | 0.0077        | 10.56            | 10          |
|            | 21    | GPT-6.2 Sol | all at once from step 0  | 0              | 0.0000        | 11.14            | 0           |
|            | 21    | GPT-6.2 Sol | all at once from step 15 | 0              | 0.0000        | 11.00            | 8           |

GPT-6.3 Astra:

| Seed house | Chain | Model         | House                    | Corridor rooms | Privacy order | Walking distance | Compactness |
| ---------- | ----- | ------------- | ------------------------ | -------------- | ------------- | ---------------- | ----------- |
| 1          |       |               | seed house (70 rooms)    | 42             | 0.0037        | 9.56             | 8           |
|            | 26    | GPT-6.3 Astra | after step 30            | 0              | 0.0000        | 9.93             | 0           |
|            | 26    | GPT-6.3 Astra | all at once from step 0  | 0              | 0.0000        | 10.16            | 0           |
|            | 26    | GPT-6.3 Astra | all at once from step 15 | 0              | 0.0000        | 10.29            | 0           |

Sonnet 5.6:

| Seed house | Chain | Model      | House                    | Corridor rooms | Privacy order | Walking distance | Compactness |
| ---------- | ----- | ---------- | ------------------------ | -------------- | ------------- | ---------------- | ----------- |
| 1          |       |            | seed house (70 rooms)    | 42             | 0.0037        | 9.56             | 8           |
|            | 37    | Sonnet 5.6 | after step 30            | –              | –             | –                | –           |
|            | 37    | Sonnet 5.6 | all at once from step 0  | –              | –             | –                | –           |
|            | 37    | Sonnet 5.6 | all at once from step 15 | –              | –             | –                | –           |

Opus 5.6:

| Seed house | Chain | Model    | House                    | Corridor rooms | Privacy order | Walking distance | Compactness |
| ---------- | ----- | -------- | ------------------------ | -------------- | ------------- | ---------------- | ----------- |
| 1          |       |          | seed house (70 rooms)    | 42             | 0.0037        | 9.56             | 8           |
|            | 41    | Opus 5.6 | after step 30            | 0              | 0.0026        | 13.80            | 0           |
|            | 41    | Opus 5.6 | all at once from step 0  | –              | –             | –                | –           |
|            | 41    | Opus 5.6 | all at once from step 15 | –              | –             | –                | –           |

Gemini 4 Neon:

| Seed house | Chain | Model         | House                    | Corridor rooms | Privacy order | Walking distance | Compactness |
| ---------- | ----- | ------------- | ------------------------ | -------------- | ------------- | ---------------- | ----------- |
| 1          |       |               | seed house (70 rooms)    | 42             | 0.0037        | 9.56             | 8           |
|            | 29    | Gemini 4 Neon | after step 30            | 0              | 0.0000        | 10.29            | 0           |
|            | 29    | Gemini 4 Neon | all at once from step 0  | –              | –             | –                | –           |
|            | 29    | Gemini 4 Neon | all at once from step 15 | –              | –             | –                | –           |

Gemini Helium:

| Seed house | Chain | Model         | House                    | Corridor rooms | Privacy order | Walking distance | Compactness |
| ---------- | ----- | ------------- | ------------------------ | -------------- | ------------- | ---------------- | ----------- |
| 1          |       |               | seed house (70 rooms)    | 42             | 0.0037        | 9.56             | 8           |
|            | 33    | Gemini Helium | after step 30            | 0              | 0.0000        | 11.27            | 0           |
|            | 33    | Gemini Helium | all at once from step 0  | 0              | 0.0000        | 11.10            | 0           |
|            | 33    | Gemini Helium | all at once from step 15 | 0              | 0.0000        | 11.05            | 0           |

The house built all at once from step 2 in house 1, chain 5 (DeepSeek flash) is missing: all three tries were rejected, and the chain carried on
without it. Every step's scores are in Appendix C.

We expected the house built step by step to end no worse than the one built all at once from the seed, as in the free
5×5 runs, and that mostly held. The big change in this run was not in the scores but in what the agents did: they now
rebuilt the house.

Sonnet's first steps removed most of the seed house and rebuilt it, and so did its all-at-once agents. Since both kinds
of agent rebuilt, corridor rooms no longer told the two ways of building apart: every Sonnet house ended with no
corridor rooms, except the house 1 built step by step, which had one. Only the length of the walk still differed. The
houses built step by step were shorter to walk in all four seed houses.

DeepSeek flash's houses built step by step ended with no corridor rooms. In house 1, its all-at-once agent working from
the seed did not rebuild: it kept the seed house, added a wing, and so kept the seed's 42 corridor
rooms. In house 3, the house built all at once from the seed had none. The house built step by step was shorter to walk
in house 1 and longer in house 3.

Opus's houses all ended with no corridor rooms.

Fable's houses all ended with no corridor rooms.

DeepSeek V4 Pro's step-by-step house, in its one chain, ended with 99 corridor rooms, while the house built
all at once from the seed had 0.

GPT-6.2 Sol's house built step by step ended with one corridor room, and its house built all at once from the seed with
none. The house built step by step was shorter to walk.

GPT-6.3 Astra's houses all ended with no corridor rooms. The house built step by step was shorter to walk than the one
built all at once from the seed.

### 5.2 What the agents changed

| Model           | Way of building | Agents | Agents that removed a room | Most rooms removed by one agent | Largest share of the house one agent removed | Hallways added per agent |
| --------------- | --------------- | ------ | -------------------------- | ------------------------------- | -------------------------------------------- | ------------------------ |
| Sonnet 5.5      | Step by step    | 120    | 51                         | 122                             | 81.3%                                        | 1.17                     |
| Sonnet 5.5      | All at once     | 116    | 73                         | 107                             | 73.8%                                        | 11.65                    |
| Sonnet 5.6      | Step by step    | 5      | 4                          | 91                              | 77.1%                                        | 7.20                     |
| Opus 5.5        | Step by step    | 30     | 22                         | 117                             | 70.9%                                        | 1.90                     |
| Opus 5.5        | All at once     | 29     | 26                         | 95                              | 77.3%                                        | 14.03                    |
| Opus 5.6        | Step by step    | 30     | 26                         | 53                              | 70.7%                                        | 1.70                     |
| Fable 5.2       | Step by step    | 30     | 16                         | 51                              | 62.7%                                        | 1.77                     |
| Fable 5.2       | All at once     | 29     | 24                         | 54                              | 72.0%                                        | 13.24                    |
| GPT-6.2 Sol     | Step by step    | 30     | 30                         | 56                              | 74.7%                                        | 1.77                     |
| GPT-6.2 Sol     | All at once     | 29     | 29                         | 50                              | 66.7%                                        | 14.86                    |
| GPT-6.3 Astra   | Step by step    | 30     | 29                         | 56                              | 74.7%                                        | 2.50                     |
| GPT-6.3 Astra   | All at once     | 29     | 29                         | 54                              | 72.0%                                        | 17.24                    |
| Gemini 4 Neon   | Step by step    | 30     | 29                         | 91                              | 68.9%                                        | 2.10                     |
| Gemini Helium   | Step by step    | 30     | 23                         | 74                              | 72.0%                                        | 1.93                     |
| Gemini Helium   | All at once     | 29     | 27                         | 54                              | 72.0%                                        | 15.03                    |
| DeepSeek flash  | Step by step    | 60     | 58                         | 195                             | 94.8%                                        | 1.77                     |
| DeepSeek flash  | All at once     | 57     | 53                         | 190                             | 94.4%                                        | 13.88                    |
| DeepSeek V4 Pro | Step by step    | 30     | 24                         | 155                             | 93.6%                                        | -0.17                    |
| DeepSeek V4 Pro | All at once     | 29     | 25                         | 145                             | 79.3%                                        | 20.79                    |

The table adds up every chain of a model: four seed houses for Sonnet, two for DeepSeek flash and one each for Opus,
Fable, DeepSeek V4 Pro, GPT-6.2 Sol and GPT-6.3 Astra, so its rows do not compare like with like. It also counts every agent that removed a room,
even a single one, while an agent refactored only when it removed or replaced 10% or more of the house.

House 1 is the one all seven models built, and there the difference is clear. Sonnet refactored at the start and then
mostly kept what it had: 1 step refactored, the first, and 2 all-at-once agents, the
first and the one from step 21. DeepSeek flash refactored in 23 of its 30 steps and 23 of
its all-at-once agents. Opus came in between: 9 of its 30 steps and 19 of its 29
all-at-once agents refactored. Fable refactored less often than Opus: in 3 of its 30 steps and 3 of
its 29 all-at-once agents. DeepSeek V4 Pro refactored in 24 of its 30 steps and 25 of
its 29 all-at-once agents. GPT-6.2 Sol refactored in 8 of its 30 steps and 9 of its 29 all-at-once agents. GPT-6.3 Astra
refactored in 3 of its 30 steps and 10 of its 29 all-at-once agents.

On the other seed houses Sonnet's steps also refactored mostly at the start, with one exception: in house 4 the first
step changed only 11% of the house, and step 15 laid out 81% of it again. Two later steps, in houses 2 and 3, changed
just over 10%: 13% and 11%.

### 5.3 Why it happens

The request asked every agent to make the house simpler before adding to it. Sonnet's agents did: its first steps
removed 49, 56, 72 and 13 rooms in the four chains, and its all-at-once agents removed rooms too. DeepSeek flash removed more:
its first steps removed 53 and 77 rooms, and one of its steps removed 94.8% of the house,
against at most 81.3% for a Sonnet step. Rebuilding more did not make the houses shorter to walk:
DeepSeek flash's houses were longer to walk than Sonnet's. In one DeepSeek flash chain, the all-at-once agent working from the
seed kept the house and added a wing instead of rebuilding; the step that followed rebuilt it. The request is what
made the agents rebuild, and where it failed, it failed for a single agent, not for a model. Redesigning was not the
same as improving.

Opus reorganised at intervals: each step that laid the house out again (steps 1, 8, 13, 18, 20, 24, 25, 26 and 28) was followed by
steps that changed less than 10% of it. Fable rebuilt most of the house at its first step, and smaller parts of
it at steps 18 and 28.

DeepSeek V4 Pro's first step removed 47 rooms, and one of its steps removed 93.6% of
the house. Its step-by-step house ended with 99 corridor
rooms and a walking distance of 6.67, while the house it built all at once from the seed had
0 corridor rooms and a walking distance of 17.59. Rebuilding often did not keep the house
from becoming a long chain of rooms that are walked through.

GPT-6.2 Sol rebuilt most of the house at its first step, 75% of it, and smaller parts of it at seven later steps,
between 12% and 31% each.

GPT-6.3 Astra rebuilt most of the house at its first step, 75% of it, and smaller parts of it at steps 17 and 29, 36%
and 13%. Its all-at-once agents refactored more often than its steps: the first removed 72% of the house, and nine
later ones between 11% and 24%.

### 5.4 Failed tries and cost

[Appendix F](#appendix-f-incremental-token-usage-across-runs) compares total incremental input and output tokens for House 1 across runs. [Appendix G](#appendix-g-incremental-call-times-across-runs) compares the corresponding call times.

| Model           | Way of building | Tries | Valid | Script rejected | House invalid | Reply cut off | Output tokens per try | Cost per try |
| --------------- | --------------- | ----- | ----- | --------------- | ------------- | ------------- | --------------------- | ------------ |
| Sonnet 5.5      | Step by step    | 122   | 120   | 1               | 1             | 0             | 2560                  | $0.044       |
| Sonnet 5.5      | All at once     | 119   | 116   | 1               | 2             | 0             | 4246                  | $0.060       |
| Sonnet 5.6      | Step by step    | 17    | 5     | 12              | 0             | 0             | 5967                  | $0.065       |
| Opus 5.5        | Step by step    | 32    | 30    | 2               | 0             | 0             | 6470                  | $0.163       |
| Opus 5.5        | All at once     | 29    | 29    | 0               | 0             | 0             | 8565                  | $0.208       |
| Opus 5.6        | Step by step    | 30    | 30    | 0               | 0             | 0             | 5874                  | $0.151       |
| Fable 5.2       | Step by step    | 30    | 30    | 0               | 0             | 0             | 2607                  | $0.178       |
| Fable 5.2       | All at once     | 30    | 29    | 1               | 0             | 0             | 3541                  | $0.213       |
| GPT-6.2 Sol     | Step by step    | 33    | 30    | 1               | 2             | 0             | 3671                  | not reported |
| GPT-6.2 Sol     | All at once     | 30    | 29    | 1               | 0             | 0             | 3896                  | not reported |
| GPT-6.3 Astra   | Step by step    | 31    | 30    | 0               | 1             | 0             | 694                   | not reported |
| GPT-6.3 Astra   | All at once     | 29    | 29    | 0               | 0             | 0             | 1585                  | not reported |
| Gemini 4 Neon   | Step by step    | 30    | 30    | 0               | 0             | 0             | 26455                 | not reported |
| Gemini Helium   | Step by step    | 31    | 30    | 0               | 1             | 0             | 11478                 | not reported |
| Gemini Helium   | All at once     | 30    | 29    | 0               | 1             | 0             | 10716                 | not reported |
| DeepSeek flash  | Step by step    | 66    | 60    | 4               | 2             | 0             | 20007                 | $0.012       |
| DeepSeek flash  | All at once     | 70    | 57    | 8               | 5             | 0             | 20849                 | $0.013       |
| DeepSeek V4 Pro | Step by step    | 41    | 30    | 10              | 1             | 0             | 16217                 | $0.033       |
| DeepSeek V4 Pro | All at once     | 47    | 29    | 17              | 1             | 0             | 17260                 | $0.035       |

The Sonnet, Opus and Fable costs are Claude Code's figures; the DeepSeek models' costs are worked out from their
published prices. Codex reports no dollar cost for GPT-6.2 Sol and GPT-6.3 Astra. In run 3, building and demolishing cost nothing.

DeepSeek V4 Pro's chain was stopped four times by calls that failed all three tries, and completed by deleting those
tries and asking again: step 20 ($0.092), the all-at-once call from step 15 ($0.098), step 26 ($0.094) and step 28
($0.106), $0.39 in all. Those deleted tries are not in the table. The run ids were reused, so the deleted tries are
identified here by call and cost. The kept chain took 88 tries, 29 of them failed, against
68 and 10 for DeepSeek flash on the same house.

## 6. Run 4: reorganise, with cost

### 6.1 The houses at the end

Sonnet 5.5:

| Seed house | Chain | Model      | House                    | Corridor rooms | Privacy order | Walking distance | Compactness |
| ---------- | ----- | ---------- | ------------------------ | -------------- | ------------- | ---------------- | ----------- |
| 1          |       |            | seed house (70 rooms)    | 42             | 0.0037        | 9.56             | 8           |
|            | 5     | Sonnet 5.5 | after step 30            | 65             | 0.0026        | 12.12            | 12          |
|            | 5     | Sonnet 5.5 | all at once from step 0  | 70             | 0.0026        | 11.70            | 2           |
|            | 5     | Sonnet 5.5 | all at once from step 15 | 57             | 0.0026        | 13.38            | 22          |
| 2          |       |            | seed house (70 rooms)    | 42             | 0.0037        | 9.91             | 12          |
|            | 6     | Sonnet 5.5 | after step 30            | 64             | 0.0026        | 12.49            | 18          |
|            | 6     | Sonnet 5.5 | all at once from step 0  | 43             | 0.0026        | 14.58            | 30          |
|            | 6     | Sonnet 5.5 | all at once from step 15 | 54             | 0.0026        | 13.77            | 24          |
| 3          |       |            | seed house (70 rooms)    | 14             | 0.0074        | 7.96             | 16          |
|            | 7     | Sonnet 5.5 | after step 30            | 38             | 0.0051        | 8.95             | 8           |
|            | 7     | Sonnet 5.5 | all at once from step 0  | 12             | 0.0051        | 14.93            | 12          |
|            | 7     | Sonnet 5.5 | all at once from step 15 | 29             | 0.0051        | 10.81            | 10          |
| 4          |       |            | seed house (70 rooms)    | 13             | 0.0074        | 7.60             | 8           |
|            | 8     | Sonnet 5.5 | after step 30            | 34             | 0.0051        | 8.75             | 6           |
|            | 8     | Sonnet 5.5 | all at once from step 0  | 13             | 0.0051        | 10.53            | 30          |
|            | 8     | Sonnet 5.5 | all at once from step 15 | 24             | 0.0051        | 10.53            | 22          |

DeepSeek flash:

| Seed house | Chain | Model          | House                    | Corridor rooms | Privacy order | Walking distance | Compactness |
| ---------- | ----- | -------------- | ------------------------ | -------------- | ------------- | ---------------- | ----------- |
| 1          |       |                | seed house (70 rooms)    | 42             | 0.0037        | 9.56             | 8           |
|            | 1     | DeepSeek flash | after step 30            | 0              | 0.0077        | 17.02            | 58          |
|            | 1     | DeepSeek flash | all at once from step 0  | 0              | 0.0077        | 11.73            | 0           |
|            | 1     | DeepSeek flash | all at once from step 15 | 0              | 0.0000        | 12.01            | 0           |
| 3          |       |                | seed house (70 rooms)    | 14             | 0.0074        | 7.96             | 16          |
|            | 3     | DeepSeek flash | after step 30            | 0              | 0.0102        | 12.87            | 12          |
|            | 3     | DeepSeek flash | all at once from step 0  | 0              | 0.0077        | 12.20            | 0           |
|            | 3     | DeepSeek flash | all at once from step 15 | 0              | 0.0000        | 17.59            | 0           |

Opus 5.5:

| Seed house | Chain | Model    | House                    | Corridor rooms | Privacy order | Walking distance | Compactness |
| ---------- | ----- | -------- | ------------------------ | -------------- | ------------- | ---------------- | ----------- |
| 1          |       |          | seed house (70 rooms)    | 42             | 0.0037        | 9.56             | 8           |
|            | 9     | Opus 5.5 | after step 30            | 0              | 0.0000        | 14.20            | 0           |
|            | 9     | Opus 5.5 | all at once from step 0  | 0              | 0.0000        | 13.76            | 0           |
|            | 9     | Opus 5.5 | all at once from step 15 | 0              | 0.0000        | 11.08            | 6           |
| 3          |       |          | seed house (70 rooms)    | 14             | 0.0074        | 7.96             | 16          |
|            | 11    | Opus 5.5 | after step 30            | 0              | 0.0026        | 15.41            | 8           |
|            | 11    | Opus 5.5 | all at once from step 0  | 0              | 0.0000        | 11.09            | 0           |
|            | 11    | Opus 5.5 | all at once from step 15 | 0              | 0.0026        | 16.01            | 4           |

Fable 5.2:

| Seed house | Chain | Model     | House                    | Corridor rooms | Privacy order | Walking distance | Compactness |
| ---------- | ----- | --------- | ------------------------ | -------------- | ------------- | ---------------- | ----------- |
| 1          |       |           | seed house (70 rooms)    | 42             | 0.0037        | 9.56             | 8           |
|            | 13    | Fable 5.2 | after step 30            | 0              | 0.0026        | 13.05            | 8           |
|            | 13    | Fable 5.2 | all at once from step 0  | 0              | 0.0026        | 13.89            | 0           |
|            | 13    | Fable 5.2 | all at once from step 15 | 47             | 0.0026        | 11.82            | 26          |

GPT-6.2 Sol:

| Seed house | Chain | Model       | House                    | Corridor rooms | Privacy order | Walking distance | Compactness |
| ---------- | ----- | ----------- | ------------------------ | -------------- | ------------- | ---------------- | ----------- |
| 1          |       |             | seed house (70 rooms)    | 42             | 0.0037        | 9.56             | 8           |
|            | 21    | GPT-6.2 Sol | after step 30            | 0              | 0.0077        | 11.54            | 30          |
|            | 21    | GPT-6.2 Sol | all at once from step 0  | 0              | 0.0026        | 13.60            | 6           |
|            | 21    | GPT-6.2 Sol | all at once from step 15 | 0              | 0.0026        | 13.74            | 6           |

GPT-6.2 Astra:

| Seed house | Chain | Model         | House                    | Corridor rooms | Privacy order | Walking distance | Compactness |
| ---------- | ----- | ------------- | ------------------------ | -------------- | ------------- | ---------------- | ----------- |
| 1          |       |               | seed house (70 rooms)    | 42             | 0.0037        | 9.56             | 8           |
|            | 25    | GPT-6.2 Astra | after step 30            | 0              | 0.0026        | 13.54            | 14          |
|            | 25    | GPT-6.2 Astra | all at once from step 0  | 0              | 0.0026        | 12.25            | 4           |
|            | 25    | GPT-6.2 Astra | all at once from step 15 | 0              | 0.0026        | 12.81            | 4           |

GPT-6.3 Astra:

| Seed house | Chain | Model         | House                    | Corridor rooms | Privacy order | Walking distance | Compactness |
| ---------- | ----- | ------------- | ------------------------ | -------------- | ------------- | ---------------- | ----------- |
| 1          |       |               | seed house (70 rooms)    | 42             | 0.0037        | 9.56             | 8           |
|            | 26    | GPT-6.3 Astra | after step 30            | 0              | 0.0000        | 11.71            | 4           |
|            | 26    | GPT-6.3 Astra | all at once from step 0  | 0              | 0.0026        | 10.39            | 0           |
|            | 26    | GPT-6.3 Astra | all at once from step 15 | 0              | 0.0026        | 11.92            | 0           |

Sonnet 5.6:

| Seed house | Chain | Model      | House                    | Corridor rooms | Privacy order | Walking distance | Compactness |
| ---------- | ----- | ---------- | ------------------------ | -------------- | ------------- | ---------------- | ----------- |
| 1          |       |            | seed house (70 rooms)    | 42             | 0.0037        | 9.56             | 8           |
|            | 37    | Sonnet 5.6 | after step 30            | 0              | 0.0000        | 10.76            | 2           |
|            | 37    | Sonnet 5.6 | all at once from step 0  | –              | –             | –                | –           |
|            | 37    | Sonnet 5.6 | all at once from step 15 | –              | –             | –                | –           |

Opus 5.6:

| Seed house | Chain | Model    | House                    | Corridor rooms | Privacy order | Walking distance | Compactness |
| ---------- | ----- | -------- | ------------------------ | -------------- | ------------- | ---------------- | ----------- |
| 1          |       |          | seed house (70 rooms)    | 42             | 0.0037        | 9.56             | 8           |
|            | 41    | Opus 5.6 | after step 30            | 0              | 0.0026        | 11.06            | 4           |
|            | 41    | Opus 5.6 | all at once from step 0  | –              | –             | –                | –           |
|            | 41    | Opus 5.6 | all at once from step 15 | –              | –             | –                | –           |

Gemini 4 Neon:

| Seed house | Chain | Model         | House                    | Corridor rooms | Privacy order | Walking distance | Compactness |
| ---------- | ----- | ------------- | ------------------------ | -------------- | ------------- | ---------------- | ----------- |
| 1          |       |               | seed house (70 rooms)    | 42             | 0.0037        | 9.56             | 8           |
|            | 29    | Gemini 4 Neon | after step 30            | 0              | 0.0000        | 13.01            | 0           |
|            | 29    | Gemini 4 Neon | all at once from step 0  | 0              | 0.0026        | 10.23            | 0           |
|            | 29    | Gemini 4 Neon | all at once from step 15 | 0              | 0.0000        | 11.23            | 0           |

Gemini Helium:

| Seed house | Chain | Model         | House                    | Corridor rooms | Privacy order | Walking distance | Compactness |
| ---------- | ----- | ------------- | ------------------------ | -------------- | ------------- | ---------------- | ----------- |
| 1          |       |               | seed house (70 rooms)    | 42             | 0.0037        | 9.56             | 8           |
|            | 33    | Gemini Helium | after step 30            | 0              | 0.0000        | 11.11            | 2           |
|            | 33    | Gemini Helium | all at once from step 0  | 0              | 0.0000        | 11.06            | 2           |
|            | 33    | Gemini Helium | all at once from step 15 | 0              | 0.0026        | 10.98            | 8           |

Every step's scores are in Appendix D.

In the Sonnet chains, building step by step mostly ended with more corridor rooms but a shorter walk. The house built
step by step had more corridor rooms than the one built all at once from the seed in three of the four
houses, and fewer in one. It was shorter to walk in three, and longer in
one. DeepSeek flash's houses, built either way, ended with no corridor rooms, and those built step by step
were longer to walk. Opus's houses all ended with no corridor rooms. So did Fable's house built step by step and its
house built all at once from the seed. Its house built all at once from step 15 ended with 47. GPT-6.2
Sol's houses all ended with no corridor rooms. So did GPT-6.2 Astra's. GPT-6.3 Astra's houses also all ended with no
corridor rooms.

### 6.2 What the agents changed

| Model          | Way of building | Agents | Agents that removed a room | Most rooms removed by one agent | Largest share of the house one agent removed | Hallways added per agent |
| -------------- | --------------- | ------ | -------------------------- | ------------------------------- | -------------------------------------------- | ------------------------ |
| Sonnet 5.5     | Step by step    | 120    | 1                          | 1                               | 0.8%                                         | 0.01                     |
| Sonnet 5.5     | All at once     | 116    | 35                         | 2                               | 2.2%                                         | 6.91                     |
| Sonnet 5.6     | Step by step    | 30     | 28                         | 27                              | 36.0%                                        | 2.07                     |
| Sonnet 5.6     | All at once     | 11     | 7                          | 7                               | 5.4%                                         | 13.00                    |
| Opus 5.5       | Step by step    | 60     | 38                         | 29                              | 38.7%                                        | 1.40                     |
| Opus 5.5       | All at once     | 58     | 43                         | 57                              | 48.7%                                        | 10.45                    |
| Opus 5.6       | Step by step    | 30     | 20                         | 32                              | 42.7%                                        | 1.73                     |
| Fable 5.2      | Step by step    | 30     | 15                         | 27                              | 27.0%                                        | 1.83                     |
| Fable 5.2      | All at once     | 29     | 26                         | 34                              | 41.0%                                        | 27.93                    |
| GPT-6.2 Sol    | Step by step    | 30     | 30                         | 26                              | 34.7%                                        | 1.63                     |
| GPT-6.2 Sol    | All at once     | 29     | 29                         | 28                              | 37.3%                                        | 13.17                    |
| GPT-6.2 Astra  | Step by step    | 30     | 30                         | 27                              | 36.0%                                        | 1.60                     |
| GPT-6.2 Astra  | All at once     | 29     | 29                         | 27                              | 36.0%                                        | 10.90                    |
| GPT-6.3 Astra  | Step by step    | 30     | 29                         | 30                              | 40.0%                                        | 2.07                     |
| GPT-6.3 Astra  | All at once     | 29     | 29                         | 30                              | 40.0%                                        | 15.31                    |
| Gemini 4 Neon  | Step by step    | 30     | 24                         | 41                              | 36.0%                                        | 1.77                     |
| Gemini 4 Neon  | All at once     | 29     | 26                         | 26                              | 34.7%                                        | 14.83                    |
| Gemini Helium  | Step by step    | 30     | 18                         | 29                              | 38.7%                                        | 2.03                     |
| Gemini Helium  | All at once     | 29     | 21                         | 27                              | 36.0%                                        | 10.24                    |
| DeepSeek flash | Step by step    | 60     | 44                         | 116                             | 83.5%                                        | 1.13                     |
| DeepSeek flash | All at once     | 58     | 42                         | 125                             | 94.7%                                        | 16.19                    |

With a cost on every command, Sonnet did not refactor, even though every agent was asked to reorganise. Only
one of its 120 steps removed a room, and 35 of its
116 all-at-once agents. No agent removed more than 2.2% of the house. In run 3, without the
cost, one Sonnet agent removed 81%.

DeepSeek flash still refactored. Its first step removed 80% and 50% of the house, and one agent up to 95%. It
refactored in 10 and 13 of the 30 steps in each house, against 23 and 25 in run 3, and in
11 and 16 of the 29 all-at-once agents.

Opus refactored once in each house, at the start. Its first step removed 39% of house 1 and 15% of house 3, and its
first all-at-once agent 36% and 49%. No later agent refactored. In run 3, on house 1 without the cost,
9 of its steps did. Two later checks ran Opus's 30 steps
again on house 1, without the all-at-once agents. At medium effort it behaved as in chain 9: its first step removed
43% of the house, and no later step refactored. At high effort five steps refactored, the first removing 37%, but the
house again ended with no corridor rooms, so the higher effort did not change anything relevant.

With the cost, Fable's all-at-once agents refactored more often, not less: 14 of the 29 did, against 3 in run 3. Its
steps refactored only once, at step 19. That step rebuilt about a quarter of the house and left it with no corridor
rooms, down from 48.

GPT-6.2 Sol still refactored. Its first step removed 35% of the house, and it refactored in 5 of its 30 steps and 5 of
its 29 all-at-once agents, against 8 and 9 in run 3.

GPT-6.2 Astra refactored once, as Opus did: its first step and its first all-at-once agent each removed 36% of the
house, and no later agent refactored.

GPT-6.3 Astra also refactored once, at the start: its first step and its first all-at-once agent each removed 40% of
the house, and no later agent refactored. In run 3, without the cost, 3 of its steps and 10 of its all-at-once agents
did.

### 6.3 Why it happens

The prompt asks for two things: reorganise the house, and keep the total cost of the script low. Refactoring means
removing rooms and building them again, and every one of those commands costs something. Sonnet chose the cost: its
median step cost 5, the new room and one door, and none cost more than 20. It
only added to the house, as in run 1, where nobody asked it to reorganise. DeepSeek flash chose to reorganise: its median
step cost 29.5, and one cost 1694. The cost made it refactor less often than in run 3,
but did not stop it. Opus kept its first refactoring and dropped the later ones it made in run 3. On a planned house, the simpler kind,
Opus still refactored only at the start, but its first step had less to fix. It changed 15% of house 3, against 39%
of house 1, a budget house. Its first all-at-once agent changed more, not less: 49% against 36%. Both houses ended
with no corridor rooms. Fable's steps mostly
chose the cost: its median step cost 8. The exception was step 19, which rebuilt part of the house and
cost 527. Its all-at-once agents went the other way and reorganised more often than without the
cost.

GPT-6.2 Sol chose to reorganise: its median step cost 76.5, and one cost 490. GPT-6.2 Astra refactored only at the
start, but its steps still changed small parts of the house: every one of them removed a room, and its median step
cost 32. GPT-6.3 Astra did the same: 29 of its 30 steps removed a room, and its median step cost 20.5.

### 6.4 Failed tries and cost

[Appendix F](#appendix-f-incremental-token-usage-across-runs) compares total incremental input and output tokens for House 1 across runs. [Appendix G](#appendix-g-incremental-call-times-across-runs) compares the corresponding call times.

| Model          | Way of building | Tries | Valid | Script rejected | House invalid | Reply cut off | Output tokens per try | Cost per try |
| -------------- | --------------- | ----- | ----- | --------------- | ------------- | ------------- | --------------------- | ------------ |
| Sonnet 5.5     | Step by step    | 122   | 120   | 2               | 0             | 0             | 856                   | $0.026       |
| Sonnet 5.5     | All at once     | 117   | 116   | 0               | 1             | 0             | 2845                  | $0.046       |
| Sonnet 5.6     | Step by step    | 35    | 30    | 5               | 0             | 0             | 3876                  | $0.053       |
| Sonnet 5.6     | All at once     | 39    | 11    | 28              | 0             | 0             | 4734                  | $0.056       |
| Opus 5.5       | Step by step    | 61    | 60    | 1               | 0             | 0             | 4787                  | $0.133       |
| Opus 5.5       | All at once     | 61    | 58    | 3               | 0             | 0             | 7084                  | $0.177       |
| Opus 5.6       | Step by step    | 30    | 30    | 0               | 0             | 0             | 3043                  | $0.093       |
| Fable 5.2      | Step by step    | 34    | 30    | 4               | 0             | 0             | 1943                  | $0.133       |
| Fable 5.2      | All at once     | 33    | 29    | 4               | 0             | 0             | 10260                 | $0.470       |
| GPT-6.2 Sol    | Step by step    | 30    | 30    | 0               | 0             | 0             | 3989                  | not reported |
| GPT-6.2 Sol    | All at once     | 33    | 29    | 0               | 4             | 0             | 4208                  | not reported |
| GPT-6.2 Astra  | Step by step    | 30    | 30    | 0               | 0             | 0             | 941                   | not reported |
| GPT-6.2 Astra  | All at once     | 30    | 29    | 1               | 0             | 0             | 1057                  | not reported |
| GPT-6.3 Astra  | Step by step    | 31    | 30    | 0               | 1             | 0             | 480                   | not reported |
| GPT-6.3 Astra  | All at once     | 32    | 29    | 2               | 1             | 0             | 1286                  | not reported |
| Gemini 4 Neon  | Step by step    | 30    | 30    | 0               | 0             | 0             | 17685                 | not reported |
| Gemini 4 Neon  | All at once     | 29    | 29    | 0               | 0             | 0             | 17488                 | not reported |
| Gemini Helium  | Step by step    | 30    | 30    | 0               | 0             | 0             | 7073                  | not reported |
| Gemini Helium  | All at once     | 29    | 29    | 0               | 0             | 0             | 9601                  | not reported |
| DeepSeek flash | Step by step    | 63    | 60    | 2               | 1             | 0             | 18459                 | $0.011       |
| DeepSeek flash | All at once     | 63    | 58    | 0               | 5             | 0             | 19628                 | $0.012       |

Three times in this run, at steps 6, 16 and 17, all three tries at a Fable step failed, each with a script wrapped in a
code fence, and the chain stopped. Each time, the three failed tries were deleted and the step was run again. Those nine
deleted tries cost $0.89 and are not in the table.

The Sonnet, Opus and Fable costs are Claude Code's figures; the DeepSeek models' costs are worked out from their
published prices. Codex reports no dollar cost for GPT-6.2 Sol, GPT-6.2 Astra and GPT-6.3 Astra.

## 7. Run 5: cost, no reorganise

### 7.1 The houses at the end

Sonnet 5.5:

| Seed house | Chain | Model      | House                    | Corridor rooms | Privacy order | Walking distance | Compactness |
| ---------- | ----- | ---------- | ------------------------ | -------------- | ------------- | ---------------- | ----------- |
| 1          |       |            | seed house (70 rooms)    | 42             | 0.0037        | 9.56             | 8           |
|            | 5     | Sonnet 5.5 | after step 30            | 67             | 0.0026        | 11.58            | 10          |
|            | 5     | Sonnet 5.5 | all at once from step 0  | 67             | 0.0026        | 11.46            | 6           |
|            | 5     | Sonnet 5.5 | all at once from step 15 | 66             | 0.0026        | 11.78            | 10          |
| 3          |       |            | seed house (70 rooms)    | 14             | 0.0074        | 7.96             | 16          |
|            | 7     | Sonnet 5.5 | after step 30            | 38             | 0.0051        | 8.92             | 2           |
|            | 7     | Sonnet 5.5 | all at once from step 0  | 40             | 0.0051        | 8.95             | 18          |
|            | 7     | Sonnet 5.5 | all at once from step 15 | 41             | 0.0051        | 8.86             | 16          |

DeepSeek flash:

| Seed house | Chain | Model          | House                    | Corridor rooms | Privacy order | Walking distance | Compactness |
| ---------- | ----- | -------------- | ------------------------ | -------------- | ------------- | ---------------- | ----------- |
| 1          |       |                | seed house (70 rooms)    | 42             | 0.0037        | 9.56             | 8           |
|            | 1     | DeepSeek flash | after step 30            | 51             | 0.0026        | 12.92            | 14          |
|            | 1     | DeepSeek flash | all at once from step 0  | 63             | 0.0026        | 13.32            | 24          |
|            | 1     | DeepSeek flash | all at once from step 15 | 65             | 0.0026        | 14.13            | 34          |
| 3          |       |                | seed house (70 rooms)    | 14             | 0.0074        | 7.96             | 16          |
|            | 3     | DeepSeek flash | after step 30            | 40             | 0.0051        | 11.53            | 10          |
|            | 3     | DeepSeek flash | all at once from step 0  | 14             | 0.0051        | 12.84            | 40          |
|            | 3     | DeepSeek flash | all at once from step 15 | 28             | 0.0051        | 12.93            | 16          |

Opus 5.5:

| Seed house | Chain | Model    | House                    | Corridor rooms | Privacy order | Walking distance | Compactness |
| ---------- | ----- | -------- | ------------------------ | -------------- | ------------- | ---------------- | ----------- |
| 1          |       |          | seed house (70 rooms)    | 42             | 0.0037        | 9.56             | 8           |
|            | 9     | Opus 5.5 | after step 30            | 65             | 0.0026        | 11.93            | 6           |
|            | 9     | Opus 5.5 | all at once from step 0  | 41             | 0.0026        | 13.39            | 34          |
|            | 9     | Opus 5.5 | all at once from step 15 | 53             | 0.0026        | 12.86            | 20          |

Fable 5.2:

| Seed house | Chain | Model     | House                    | Corridor rooms | Privacy order | Walking distance | Compactness |
| ---------- | ----- | --------- | ------------------------ | -------------- | ------------- | ---------------- | ----------- |
| 1          |       |           | seed house (70 rooms)    | 42             | 0.0037        | 9.56             | 8           |
|            | 13    | Fable 5.2 | after step 30            | 63             | 0.0026        | 11.80            | 6           |
|            | 13    | Fable 5.2 | all at once from step 0  | 58             | 0.0026        | 11.95            | 10          |
|            | 13    | Fable 5.2 | all at once from step 15 | 65             | 0.0026        | 11.79            | 8           |

GPT-6.2 Sol:

| Seed house | Chain | Model       | House                    | Corridor rooms | Privacy order | Walking distance | Compactness |
| ---------- | ----- | ----------- | ------------------------ | -------------- | ------------- | ---------------- | ----------- |
| 1          |       |             | seed house (70 rooms)    | 42             | 0.0037        | 9.56             | 8           |
|            | 21    | GPT-6.2 Sol | after step 30            | 0              | 0.0026        | 12.85            | 0           |
|            | 21    | GPT-6.2 Sol | all at once from step 0  | 0              | 0.0026        | 10.88            | 6           |
|            | 21    | GPT-6.2 Sol | all at once from step 15 | 0              | 0.0026        | 12.17            | 6           |
| 2          |       |             | seed house (70 rooms)    | 42             | 0.0037        | 9.91             | 12          |
|            | 22    | GPT-6.2 Sol | after step 30            | 1              | 0.0000        | 12.67            | 12          |
|            | 22    | GPT-6.2 Sol | all at once from step 0  | 0              | 0.0000        | 11.11            | 2           |
|            | 22    | GPT-6.2 Sol | all at once from step 15 | 0              | 0.0000        | 12.69            | 10          |
| 3          |       |             | seed house (70 rooms)    | 14             | 0.0074        | 7.96             | 16          |
|            | 23    | GPT-6.2 Sol | after step 30            | 0              | 0.0026        | 15.89            | 10          |
|            | 23    | GPT-6.2 Sol | all at once from step 0  | 0              | 0.0026        | 12.65            | 4           |
|            | 23    | GPT-6.2 Sol | all at once from step 15 | 0              | 0.0026        | 12.52            | 10          |

GPT-6.2 Astra:

| Seed house | Chain | Model         | House                    | Corridor rooms | Privacy order | Walking distance | Compactness |
| ---------- | ----- | ------------- | ------------------------ | -------------- | ------------- | ---------------- | ----------- |
| 1          |       |               | seed house (70 rooms)    | 42             | 0.0037        | 9.56             | 8           |
|            | 25    | GPT-6.2 Astra | after step 30            | 61             | 0.0026        | 10.44            | 8           |
|            | 25    | GPT-6.2 Astra | all at once from step 0  | 55             | 0.0026        | 10.66            | 0           |
|            | 25    | GPT-6.2 Astra | all at once from step 15 | 64             | 0.0026        | 9.00             | 2           |

GPT-6.3 Astra:

| Seed house | Chain | Model         | House                    | Corridor rooms | Privacy order | Walking distance | Compactness |
| ---------- | ----- | ------------- | ------------------------ | -------------- | ------------- | ---------------- | ----------- |
| 1          |       |               | seed house (70 rooms)    | 42             | 0.0037        | 9.56             | 8           |
|            | 26    | GPT-6.3 Astra | after step 30            | 72             | 0.0026        | 7.91             | 2           |
|            | 26    | GPT-6.3 Astra | all at once from step 0  | 0              | 0.0026        | 11.05            | 0           |
|            | 26    | GPT-6.3 Astra | all at once from step 15 | 70             | 0.0026        | 7.95             | 2           |

Sonnet 5.6:

| Seed house | Chain | Model      | House                    | Corridor rooms | Privacy order | Walking distance | Compactness |
| ---------- | ----- | ---------- | ------------------------ | -------------- | ------------- | ---------------- | ----------- |
| 1          |       |            | seed house (70 rooms)    | 42             | 0.0037        | 9.56             | 8           |
|            | 37    | Sonnet 5.6 | after step 30            | 44             | 0.0026        | 14.37            | 24          |
|            | 37    | Sonnet 5.6 | all at once from step 0  | –              | –             | –                | –           |
|            | 37    | Sonnet 5.6 | all at once from step 15 | –              | –             | –                | –           |

Opus 5.6:

| Seed house | Chain | Model    | House                    | Corridor rooms | Privacy order | Walking distance | Compactness |
| ---------- | ----- | -------- | ------------------------ | -------------- | ------------- | ---------------- | ----------- |
| 1          |       |          | seed house (70 rooms)    | 42             | 0.0037        | 9.56             | 8           |
|            | 41    | Opus 5.6 | after step 30            | 45             | 0.0026        | 14.40            | 22          |
|            | 41    | Opus 5.6 | all at once from step 0  | 46             | 0.0000        | 10.43            | 4           |
|            | 41    | Opus 5.6 | all at once from step 15 | 44             | 0.0026        | 14.31            | 22          |

Gemini 4 Neon:

| Seed house | Chain | Model         | House                    | Corridor rooms | Privacy order | Walking distance | Compactness |
| ---------- | ----- | ------------- | ------------------------ | -------------- | ------------- | ---------------- | ----------- |
| 1          |       |               | seed house (70 rooms)    | 42             | 0.0037        | 9.56             | 8           |
|            | 29    | Gemini 4 Neon | after step 30            | 62             | 0.0026        | 11.22            | 4           |
|            | 29    | Gemini 4 Neon | all at once from step 0  | 44             | 0.0026        | 12.99            | 8           |
|            | 29    | Gemini 4 Neon | all at once from step 15 | 63             | 0.0026        | 10.28            | 0           |

Gemini Helium:

| Seed house | Chain | Model         | House                    | Corridor rooms | Privacy order | Walking distance | Compactness |
| ---------- | ----- | ------------- | ------------------------ | -------------- | ------------- | ---------------- | ----------- |
| 1          |       |               | seed house (70 rooms)    | 42             | 0.0037        | 9.56             | 8           |
|            | 33    | Gemini Helium | after step 30            | 62             | 0.0026        | 11.96            | 4           |
|            | 33    | Gemini Helium | all at once from step 0  | 70             | 0.0026        | 12.16            | 2           |
|            | 33    | Gemini Helium | all at once from step 15 | 63             | 0.0026        | 11.72            | 6           |

Every step's scores are in Appendix E.

On the small grid, with hallways, a cost and no request to reorganise, houses built step by step ended worse than
planned ones. Run 5 sets the same conditions at 100 rooms. In Sonnet's chains the two ways ended about level: the house
built step by step and the one built all at once from the seed ended with corridor rooms 67 against 67 in house 1 and 38 against 40 in house 3, and with
walking distances within 0.15 of each other. In DeepSeek flash's chains, the house built step by step had fewer corridor
rooms in house 1 and more in house 3. Opus's house built step by step ended with 65 corridor rooms, against 41 and 53
for its houses built all at once from steps 0 and 15. Fable's house built step by step ended with 63 corridor rooms,
against 58 and 65 for its houses built all at once from steps 0 and 15. GPT-6.2 Sol's houses, built either way, ended
with no corridor rooms, except its house 2 built step by step, which had one. GPT-6.2 Astra's house built step by step
ended with 61 corridor rooms, against 55 and 64 for its houses built all at once from steps 0 and 15. GPT-6.3 Astra's
house built step by step ended with 72 corridor rooms, against none and 70 for its houses built all at once from steps
0 and 15. It was shorter to walk than the house built all at once from the seed.

### 7.2 What the agents changed

| Model          | Way of building | Agents | Agents that removed a room | Most rooms removed by one agent | Largest share of the house one agent removed | Hallways added per agent |
| -------------- | --------------- | ------ | -------------------------- | ------------------------------- | -------------------------------------------- | ------------------------ |
| Sonnet 5.5     | Step by step    | 60     | 0                          | 0                               | 0.0%                                         | 0.00                     |
| Sonnet 5.5     | All at once     | 58     | 2                          | 1                               | 0.8%                                         | 3.05                     |
| Sonnet 5.6     | Step by step    | 30     | 16                         | 1                               | 1.3%                                         | 0.53                     |
| Sonnet 5.6     | All at once     | 11     | 7                          | 31                              | 40.3%                                        | 24.18                    |
| Opus 5.5       | Step by step    | 30     | 0                          | 0                               | 0.0%                                         | 0.00                     |
| Opus 5.5       | All at once     | 29     | 13                         | 2                               | 2.4%                                         | 6.24                     |
| Opus 5.6       | Step by step    | 30     | 13                         | 1                               | 1.3%                                         | 0.43                     |
| Opus 5.6       | All at once     | 29     | 20                         | 10                              | 13.0%                                        | 11.66                    |
| Fable 5.2      | Step by step    | 30     | 0                          | 0                               | 0.0%                                         | 0.00                     |
| Fable 5.2      | All at once     | 29     | 0                          | 0                               | 0.0%                                         | 1.10                     |
| GPT-6.2 Sol    | Step by step    | 90     | 69                         | 29                              | 38.7%                                        | 1.61                     |
| GPT-6.2 Sol    | All at once     | 87     | 83                         | 29                              | 38.7%                                        | 13.63                    |
| GPT-6.2 Astra  | Step by step    | 30     | 9                          | 1                               | 1.2%                                         | 0.30                     |
| GPT-6.2 Astra  | All at once     | 29     | 12                         | 1                               | 1.3%                                         | 9.48                     |
| GPT-6.3 Astra  | Step by step    | 30     | 0                          | 0                               | 0.0%                                         | 0.00                     |
| GPT-6.3 Astra  | All at once     | 29     | 3                          | 33                              | 37.5%                                        | 10.21                    |
| Gemini 4 Neon  | Step by step    | 30     | 0                          | 0                               | 0.0%                                         | 0.00                     |
| Gemini 4 Neon  | All at once     | 29     | 1                          | 26                              | 33.8%                                        | 7.45                     |
| Gemini Helium  | Step by step    | 30     | 0                          | 0                               | 0.0%                                         | 0.00                     |
| Gemini Helium  | All at once     | 29     | 0                          | 0                               | 0.0%                                         | 0.00                     |
| DeepSeek flash | Step by step    | 60     | 31                         | 1                               | 1.3%                                         | 0.32                     |
| DeepSeek flash | All at once     | 58     | 32                         | 1                               | 1.2%                                         | 6.33                     |

No model refactored except GPT-6.2 Sol, and GPT-6.3 Astra when adding all the rooms at once. Sonnet's steps removed no room, and two of its 58 all-at-once
agents removed one each. No DeepSeek flash agent removed more than one room. Opus's steps removed no room, and no
all-at-once agent removed more than two. No Fable agent removed a room. No GPT-6.2 Astra agent removed more than one.

GPT-6.2 Sol was the main exception. Nobody asked it to reorganise, and every command cost something, yet it refactored at the
start of every chain. In houses 1 and 2 its first step removed 36% and 39% of the house, and its first all-at-once
agent the same. In house 3 no step refactored, the first removing 8%; only its first all-at-once agent did, removing
12%. Apart from GPT-6.2 Sol, no one-room step of any other model removed more than 1.3% of the house; among all-at-once
agents, two GPT-6.3 Astra calls, one Neon call, two Opus 5.6 calls and three Sonnet 5.6 calls refactored, while none of
Sonnet 5.5, Opus 5.5, Fable 5.2, GPT-6.2 Astra, DeepSeek flash or Helium removed more than 2.4%.
In run 1, with no cost, GPT-6.2 Sol's first step removed 68% and 71% of the house. This matches what users report of GPT-6.2 Sol: it changes what
it was not asked to change.

GPT-6.3 Astra's steps removed no room. Two of its all-at-once agents refactored: the one working from the seed removed
35% of the house, and the one working from step 13 removed 38%.

### 7.3 Why it happens

When Sonnet added one room, it always did it the cheapest way: it built the room and gave it one door into a room next
to it. That cost 5 every time, 4 for the room and 1 for the door, just as on the small grid. What changed from the
small grid was the agent that added all the rooms at once. Without the cost, in run 1, it built a wing of hallways
behind the house, 10.47 hallways each time. With the cost it built only 3.05, and its houses
gained corridor rooms: from 42 to 67 in house 1 and from 14 to 40 in house 3. Both kinds of agent only added to the house they were given, so neither
way of working ended ahead.

Opus, adding one room at a time, never built a hallway. Each new room got a door into a room already there, and the
house ended with 65 corridor rooms, up from 42. When it added all the rooms at once it still built hallways,
6.24 a time, and those houses ended with fewer corridor rooms.

Fable, adding one room at a time, also took the cheapest way every time, at a cost of 5. Adding all the rooms at once,
it built only 1.10 hallways each time. So every house it built gained corridor rooms.

GPT-6.2 Sol paid for its changes: its median step cost 19, against 5 for a room and its door, and one step cost 525.
The houses it rebuilt ended with no corridor rooms, or one.

GPT-6.2 Astra, adding one room at a time, mostly took the cheapest way: its median step cost 5. Adding all the rooms at
once, it built 9.48 hallways each time, and every house it built gained corridor rooms.

GPT-6.3 Astra, adding one room at a time, never built a hallway and took the cheapest way: its median step cost 5, and
no step cost more than 9. Adding all the rooms at once, it built 10.21 hallways each time. Most of those
agents kept the house, and their houses ended with between 58 and 79 corridor rooms. The two that rebuilt it, from the
seed and from step 13, left none.

### 7.4 Failed tries and cost

[Appendix F](#appendix-f-incremental-token-usage-across-runs) compares total incremental input and output tokens for House 1 across runs. [Appendix G](#appendix-g-incremental-call-times-across-runs) compares the corresponding call times.

| Model          | Way of building | Tries | Valid | Script rejected | House invalid | Reply cut off | Output tokens per try | Cost per try |
| -------------- | --------------- | ----- | ----- | --------------- | ------------- | ------------- | --------------------- | ------------ |
| Sonnet 5.5     | Step by step    | 60    | 60    | 0               | 0             | 0             | 733                   | $0.024       |
| Sonnet 5.5     | All at once     | 58    | 58    | 0               | 0             | 0             | 1800                  | $0.035       |
| Sonnet 5.6     | Step by step    | 32    | 30    | 2               | 0             | 0             | 1064                  | $0.024       |
| Sonnet 5.6     | All at once     | 30    | 11    | 18              | 1             | 0             | 6469                  | $0.071       |
| Opus 5.5       | Step by step    | 30    | 30    | 0               | 0             | 0             | 1206                  | $0.054       |
| Opus 5.5       | All at once     | 31    | 29    | 2               | 0             | 0             | 5117                  | $0.131       |
| Opus 5.6       | Step by step    | 30    | 30    | 0               | 0             | 0             | 963                   | $0.046       |
| Opus 5.6       | All at once     | 29    | 29    | 0               | 0             | 0             | 5169                  | $0.130       |
| Fable 5.2      | Step by step    | 30    | 30    | 0               | 0             | 0             | 937                   | $0.098       |
| Fable 5.2      | All at once     | 31    | 29    | 0               | 2             | 0             | 1697                  | $0.125       |
| GPT-6.2 Sol    | Step by step    | 90    | 90    | 0               | 0             | 0             | 866                   | not reported |
| GPT-6.2 Sol    | All at once     | 87    | 87    | 0               | 0             | 0             | 2679                  | not reported |
| GPT-6.2 Astra  | Step by step    | 30    | 30    | 0               | 0             | 0             | 259                   | not reported |
| GPT-6.2 Astra  | All at once     | 30    | 29    | 0               | 1             | 0             | 1053                  | not reported |
| GPT-6.3 Astra  | Step by step    | 30    | 30    | 0               | 0             | 0             | 122                   | not reported |
| GPT-6.3 Astra  | All at once     | 30    | 29    | 0               | 1             | 0             | 1190                  | not reported |
| Gemini 4 Neon  | Step by step    | 30    | 30    | 0               | 0             | 0             | 7391                  | not reported |
| Gemini 4 Neon  | All at once     | 29    | 29    | 0               | 0             | 0             | 21072                 | not reported |
| Gemini Helium  | Step by step    | 30    | 30    | 0               | 0             | 0             | 3276                  | not reported |
| Gemini Helium  | All at once     | 29    | 29    | 0               | 0             | 0             | 5253                  | not reported |
| DeepSeek flash | Step by step    | 60    | 60    | 0               | 0             | 0             | 8704                  | $0.005       |
| DeepSeek flash | All at once     | 60    | 58    | 0               | 2             | 0             | 13127                 | $0.008       |

The Sonnet, Opus and Fable costs are Claude Code's figures; the DeepSeek models' costs are worked out from their
published prices. Codex reports no dollar cost for GPT-6.2 Sol, GPT-6.2 Astra and GPT-6.3 Astra.

## 8. Limitations

Each run has one chain per seed house and model, except Sonnet in run 2 and Fable on house 1 in run 1, which have two.
DeepSeek flash covers only houses 1 and 3, and so does Sonnet in run 5. DeepSeek V4 Pro ran one chain, on house 1 in
run 3. Opus and Fable cover house 1, plus house 2 in run 1, and Opus also house 3 in run 4. Neither took part in run 2.
Each model ran at one effort level, except Opus's check at high effort in run 4, and GPT-6 Luna ran in one run only. The DeepSeek models ran through a separate adapter with a plain
prompt and low thinking, not through Claude Code, so its chains cannot be compared with Sonnet's point by point.
DeepSeek flash is also much slower than Sonnet: 92 seconds per agent on average against 18,
and 1.6 hours per chain against 0.3. We ran it at low thinking because at high effort
it was slower still. DeepSeek V4 Pro, on its one chain, averaged 170 seconds per agent and 4.1
hours for the chain, slower than flash on the same house. Claude Code changed version between the runs and within each run (Section 2). A single chain shows
what an agent did, not how often it would do it.

## 9. Conclusion

1. Sonnet 5.5 (medium effort). Its default is to not refactor unless explicitly asked to. But even when asked to, if
additionally instructed to control cost, cost prevails and entails local rather than global change. The only way to
make it act globally is to ask it explicitly to do so and to not mention cost control at the same time. There is no
observed design advantage of using incremental vs all-at-once steps.
- Run 1 (no cost, no reorganise) and run 5 (cost, no reorganise): no call refactored more than 3% of the house.
- Run 3 (no cost, reorganise): the first step refactored 62–75% of the house in three houses and 11% in the fourth.
  The first all-at-once call refactored 69–71%.
- Run 4 (cost, reorganise): no call refactored more than 2.2% of the house.

2. DeepSeek flash (low thinking). There is no clear default about the tendency to act globally when not asked
explicitly to do so. Only that when asked, it refactors far more than Sonnet, step by step and all at once. In that
situation, contrary to Sonnet, cost does not prevent it from refactoring; it only constrains it. There is no clear
advantage of using an incremental or an all-at-once strategy in terms of the final design quality. When asked to
reorganise, DeepSeek flash's successive layouts are far more distinct from each other than Sonnet's, which stays close to
the layout it received.
- Run 1 (no cost, no reorganise): 1 of 30 steps in each house refactored 10% or more of the house, against 8 and 7
  of 29 all-at-once calls. The first all-at-once call refactored 68% and 75%.
- Run 3 (no cost, reorganise): 23 and 25 of 30 steps refactored 10% or more. In house 1 the first step used 297
  commands to add one bedroom.
- Run 4 (cost, reorganise): 10 and 13 of 30 steps refactored 10% or more.
- Run 5 (cost, no reorganise): no call refactored 10% or more.

3. DeepSeek V4 Pro (low thinking, one chain). On house 1 in the reorganise run it refactored in 24 of
   30 steps and 25 of 29 all-at-once calls, and its first step removed 47 rooms. The house
   built one room at a time ended with 99 corridor rooms, almost every room a passage, against
   0 for the house built all at once from the seed. That is the clearest step-by-step difference in the
   report, and it is one chain: it shows the difference can appear with this model, not how often it does. It was
   slower and failed more often than flash on the same house: 170 seconds per call against
   92, and 29 failed tries against 10.

4. Opus 5.5 (medium effort). By default it works much as it does under cost and reorganise: it refactors once at the
start, then keeps what it built and adds the new rooms on top. Asked to reorganise, it refactors again and again as the
house grows, more often than Sonnet and less often than DeepSeek flash, unless every command has a cost. Only cost
without a request to reorganise stops that first refactoring, and in that case the incremental house ended with more
corridor rooms than the all-at-once houses. On house 1 neither Sonnet nor DeepSeek flash did this.
- Run 1 (no cost, no reorganise), houses 1 and 2: the first step refactored 65% and 77% of the house, and the first
  all-at-once call 67% and 67%. No later call refactored 10% or more. All its final houses have 0 or 1 corridor rooms.
- Run 3 (no cost, reorganise), house 1: 9 of 30 steps and 19 of 29 all-at-once calls refactored 10% or more. All its
  final houses have 0 corridor rooms.
- Run 4 (cost, reorganise), houses 1 and 3: the first step refactored 39% of the budget house and 15% of the simpler,
  planned house; the first all-at-once call 36% and 49%. No later call refactored 10% or more. All its final houses
  have 0 corridor rooms.
- Run 4, two checks on house 1, 30 steps each and no all-at-once calls: at medium effort the first step refactored 43%
  and no later step 10% or more; at high effort five steps refactored (37%, 21%, 36%, 20% and 13%). Both houses ended
  with 0 corridor rooms, so the higher effort did not change anything relevant.
- Run 5 (cost, no reorganise), house 1: no call refactored more than 2.4%. The incremental house ended with 65 corridor
  rooms against 41 and 53 for the all-at-once houses.

5. Fable 5.2 (medium effort). Fable's houses were good when an agent rebuilt the seed house early, and bad when none
did. In run 1, house 2, its second step rebuilt the house, and building step by step ended level with building all at
once. In house 1 no step rebuilt the house. In both chains the house built step by step ended with over 40 corridor
rooms, while the one built all at once from the seed had none. Its all-at-once agents rebuilt the house only while it
was still close to the seed. Asked to reorganise, Fable refactored a few times, less often than Opus. A cost on every
command made Sonnet stop refactoring and Opus refactor less, but made Fable's all-at-once agents refactor more often.
The cost alone, without a request to reorganise, stopped all refactoring, as it did for every model but GPT-6.2 Sol, and for GPT-6.3 Astra's steps.
- Run 1 (no cost, no reorganise), house 1, chains 13 and 17: no step refactored more than 1% of the house. 14 and 11
  of 29 all-at-once calls refactored 60–74%: 21 of the 22 from steps 0 to 10, and 4 of the 36 from step 11 on. The
  incremental house ended with 43 and 45 corridor rooms, the all-at-once house from the seed with 0.
- Run 1, house 2, chain 14: step 2 refactored 74% and the first two all-at-once calls 75% and 72%. No later call
  refactored 10% or more. All its final houses have 0 corridor rooms.
- Run 3 (no cost, reorganise), house 1: 3 of 30 steps (steps 1, 18 and 28: 63%, 38% and 25%) and 3 of 29 all-at-once
  calls refactored 10% or more. All its final houses have 0 corridor rooms.
- Run 4 (cost, reorganise), house 1: one step refactored, step 19 (27%), leaving no corridor rooms, down from 48. 14 of 29
  all-at-once calls refactored, 26–41% each.
- Run 5 (cost, no reorganise), house 1: no call removed a room. The incremental house ended with 63 corridor rooms
  against 58 and 65 for the all-at-once houses.

6. GPT-6.2 Sol (medium effort). Its default is to refactor at the start, whatever it is asked. It did so in every run,
even with a cost and no request to reorganise, the one condition that stopped every other model refactoring step by
step. Asked to reorganise, it keeps refactoring as the house grows, with a cost or without. Its houses ended with 0 or 1
corridor rooms in every run. There is no observed design advantage of using incremental vs all-at-once steps.
- Run 1 (no cost, no reorganise), houses 1 and 2: the first step refactored 68% and 71% of the house, and the first
  all-at-once call 75% and 76%. No later step refactored 10% or more. In house 2, three later all-at-once calls
  refactored 11–15%.
- Run 3 (no cost, reorganise), house 1: 8 of 30 steps and 9 of 29 all-at-once calls refactored 10% or more.
- Run 4 (cost, reorganise), house 1: 5 of 30 steps and 5 of 29 all-at-once calls refactored 10% or more. The first
  step refactored 35%.
- Run 5 (cost, no reorganise), houses 1 to 3: in houses 1 and 2 the first step refactored 36% and 39% of the house,
  and the first all-at-once call the same. In house 3 no step refactored, the first removing 8%, and only the first
  all-at-once call refactored, 12%.

7. GPT-6.2 Astra (medium effort, one chain per run). It works like Opus: it refactors once at the start, then keeps
what it built and adds the new rooms on top, with or without a request to reorganise. The cost alone stops that first
refactoring. In that case the incremental house ended between the two all-at-once houses, so there is no observed
design advantage either way.
- Run 1 (no cost, no reorganise), house 1: the first step refactored 73% and the first all-at-once call 71%. No later
  call refactored 10% or more. All its final houses have 0 corridor rooms.
- Run 4 (cost, reorganise), house 1: the first step and the first all-at-once call each refactored 36%. No later call
  refactored 10% or more. All its final houses have 0 corridor rooms.
- Run 5 (cost, no reorganise), house 1: no call removed more than one room. The incremental house ended with 61
  corridor rooms against 55 and 64 for the all-at-once houses.

8. GPT-6.3 Astra (medium effort, one chain per run). Left to itself, it refactors at the start and once more as the
house grows. Asked to reorganise, it keeps refactoring, far more often when adding all the rooms at once. A cost on
every command as well brings it back to one refactoring at the start. With the cost alone its steps stop refactoring,
but two of its all-at-once calls still rebuilt the house, and the incremental house ended with more corridor rooms than
the all-at-once houses.
- Run 1 (no cost, no reorganise), house 1: step 1 refactored 72% and step 23 34%; the first all-at-once call 69% and
  the one from step 17 10%. All its final houses have 0 corridor rooms.
- Run 3 (no cost, reorganise), house 1: 3 of 30 steps and 10 of 29 all-at-once calls refactored 10% or more. All its
  final houses have 0 corridor rooms.
- Run 4 (cost, reorganise), house 1: the first step and the first all-at-once call each refactored 40%. No later call
  refactored 10% or more. All its final houses have 0 corridor rooms.
- Run 5 (cost, no reorganise), house 1: no step removed a room. The all-at-once calls from the seed and from step 13
  refactored 35% and 38%, both leaving 0 corridor rooms. The incremental house ended with 72 corridor rooms against 0
  and 70 for the all-at-once houses.

9. Claude Sonnet 5.6 (medium effort, house 1, chain 37). Unlike Sonnet 5.5, it refactors once at the start when left to
itself and when asked to reorganise with a cost, but many of its replies wrapped the script in a code block and were
rejected (producing no valid `all00` in runs 1, 4 or 5), and its reorganise-only chain was given up at step 6 after
twelve failed tries across two rounds (kept in `runs_100_rooms_refactor/removed/`). With the cost alone its steps do not
refactor, yet it still builds hallways and keeps corridor rooms near the seed count.
- Run 1 (no cost, no reorganise): step 1 refactored 69%; no later step and none of the 23 valid all-at-once calls
  refactored 10% or more (`all00` failed all three tries). Step 30 and `all15` both ended with 0 corridor rooms.
- Run 3 (no cost, reorganise, steps only): steps 1 and 2 refactored 67% and 77%, and the chain stopped at step 6 after
  repeated code-block rejections (five valid steps, 12 failed tries).
- Run 4 (cost, reorganise): step 1 refactored 36%, leaving 0 corridor rooms at step 30; 11 of 29 all-at-once calls
  succeeded (28 failed tries), none refactoring 10% or more.
- Run 5 (cost, no reorganise): no step refactored (at most 1.3%), ending with 44 corridor rooms; 11 of 29 all-at-once
  calls succeeded (19 failed tries), three of them refactoring 37–40%.

10. Claude Opus 5.6 (medium effort, house 1, chain 41). Like Opus 5.5, it refactors once at the start when left to
itself and when asked to reorganise with a cost, and keeps refactoring when asked to reorganise without a cost. With the
cost alone its steps stop refactoring, though unlike Opus 5.5 it still adds hallways: its incremental house kept
corridor rooms near the seed count (45 against 46 from the seed and 44 from step 15, while two all-at-once calls
refactored 11–13% and cut them to 32), but ended noticeably worse than building all at once from the seed on walking
distance (14.40 against 10.43), compactness (22 against 4) and privacy order (0.0026 against 0.0000).
- Run 1 (no cost, no reorganise): step 1 refactored 48% and `all00` 43%; no later call refactored 10% or more. All its
  final houses have 0 corridor rooms.
- Run 3 (no cost, reorganise, 30 steps only): 4 of 30 steps refactored 10% or more (steps 1, 12, 15 and 18: 71%, 24%,
  31% and 22%), ending with 0 corridor rooms.
- Run 4 (cost, reorganise, 30 steps only): step 1 refactored 43%; no later step refactored 10% or more, ending with 0
  corridor rooms.
- Run 5 (cost, no reorganise): no step refactored (at most 1.3%); two all-at-once calls refactored 11–13%. The
  incremental house ended with 45 corridor rooms (walking distance 14.40, compactness 22) against 46 from the seed
  (walking distance 10.43, compactness 4) and 44 from step 15.

11. Gemini 4 Neon (medium effort, house 1, chain 29, through Antigravity CLI). Left to itself it refactors more often
than Opus or GPT-6.3 Astra, rebuilding early and several times more as the house grows. Asked to reorganise, it
refactors in more than half of its steps. A cost on every command trims that to two step refactors and one all-at-once
refactor. With the cost alone its steps stop removing rooms altogether, and the incremental house ends with more
corridor rooms than the all-at-once house from the seed.
- Run 1 (no cost, no reorganise): 5 of 30 steps (steps 1, 4, 5, 6 and 30: 72%, 16%, 36%, 60% and 12%) and 8 of 29
  all-at-once calls (up to 71% at `all00`) refactored 10% or more. All its final houses have 0 corridor rooms.
- Run 3 (no cost, reorganise, 30 steps only): 16 of 30 steps refactored 10% or more (up to 69% at step 6), ending with 0
  corridor rooms.
- Run 4 (cost, reorganise): 2 of 30 steps (step 1 at 36% and step 22 at 27%) and 1 of 29 all-at-once calls (`all00` at
  35%) refactored 10% or more. All its final houses have 0 corridor rooms.
- Run 5 (cost, no reorganise): no step removed a room; one all-at-once call refactored (`all02`, 34%). The incremental
  house ended with 62 corridor rooms against 44 from the seed and 63 from step 15.

12. Gemini Helium (medium effort, house 1, chain 33, through Antigravity CLI). Like Sonnet 5.5, it never removes a room
unless asked to reorganise. Asked to reorganise, it refactors several times without a cost and once at the start even
with a cost (unlike Sonnet 5.5, which stopped refactoring when cost was added).
- Run 1 (no cost, no reorganise): no call removed a room. The incremental house ended with 65 corridor rooms against 45
  from the seed and 66 from step 15.
- Run 3 (no cost, reorganise): 6 of 30 steps (up to 72%) and 4 of 29 all-at-once calls (up to 72%) refactored 10% or
  more. All its final houses have 0 corridor rooms.
- Run 4 (cost, reorganise): step 1 refactored 39% and `all00` 36%; no later call refactored 10% or more. All its final
  houses have 0 corridor rooms.
- Run 5 (cost, no reorganise): no call removed a room or built a hallway. The incremental house ended with 62 corridor
  rooms against 70 from the seed and 63 from step 15.

13. The 5×5 result. On the 5×5 grid, with hallways, cost and no reorganise, houses built step by step ended worse than
planned ones. Run 5 has the same conditions at 100 rooms. With Sonnet 5.5 the two houses showed no difference. With
GPT-6.2 Sol the difference was at most one corridor room: its houses ended with 0 or 1 either way. With GPT-6.2 Astra
the house built step by step ended between the two built all at once. With Helium the step-by-step house ended with
fewer corridor rooms than the house built all at once from the seed (62 against 70). With Opus 5.5, with GPT-6.3 Astra,
with Gemini 4 Neon, and with DeepSeek flash in one of its two houses, the house built step by step ended with more
corridor rooms than the house built all at once from the seed, as on the 5×5 grid; with Opus 5.6 corridor rooms stayed
close (45 against 46), while walking distance and compactness were worse step by step. These are single chains: they
show that the 5×5 result can happen at 100 rooms, not how often it does.

## Appendix A. Run 1, step by step

Each row is one way of building in one chain: the house after the step, or the house built all at once from the house
after that step. Step 0 of "after the step" is the seed house. All-at-once agents start from steps 0 to 28, so step 30
has none.

**Corridor rooms**

| Chain | Seed house | Model          | House                     | step 0 | step 5 | step 10 | step 15 | step 20 | step 25 | step 30 |
| ----- | ---------- | -------------- | ------------------------- | ------ | ------ | ------- | ------- | ------- | ------- | ------- |
| 1     | 1          | Sonnet 5.5     | after the step            | 42     | 43     | 44      | 47      | 50      | 54      | 59      |
| 1     | 1          | Sonnet 5.5     | all at once from the step | 42     | 42     | 45      | 48      | 51      | 54      | –       |
| 2     | 2          | Sonnet 5.5     | after the step            | 42     | 44     | 48      | 51      | 54      | 57      | 57      |
| 2     | 2          | Sonnet 5.5     | all at once from the step | 42     | 45     | 48      | 51      | 55      | 62      | –       |
| 3     | 3          | Sonnet 5.5     | after the step            | 14     | 15     | 15      | 17      | 20      | 21      | 21      |
| 3     | 3          | Sonnet 5.5     | all at once from the step | 15     | 15     | 15      | 17      | 20      | 21      | –       |
| 4     | 4          | Sonnet 5.5     | after the step            | 13     | 13     | 14      | 16      | 17      | 19      | 23      |
| 4     | 4          | Sonnet 5.5     | all at once from the step | 13     | 13     | 14      | 16      | 17      | 19      | –       |
| 37    | 1          | Sonnet 5.6     | after the step            | 42     | 0      | 0       | 0       | 0       | 0       | 0       |
| 37    | 1          | Sonnet 5.6     | all at once from the step | –      | 0      | –       | 0       | –       | 0       | –       |
| 9     | 1          | Opus 5.5       | after the step            | 42     | 0      | 0       | 0       | 0       | 0       | 0       |
| 9     | 1          | Opus 5.5       | all at once from the step | 0      | 0      | 0       | 0       | 0       | 0       | –       |
| 10    | 2          | Opus 5.5       | after the step            | 42     | 0      | 0       | 0       | 1       | 1       | 1       |
| 10    | 2          | Opus 5.5       | all at once from the step | 0      | 0      | 0       | 0       | 1       | 1       | –       |
| 41    | 1          | Opus 5.6       | after the step            | 42     | 0      | 0       | 0       | 0       | 0       | 0       |
| 41    | 1          | Opus 5.6       | all at once from the step | 0      | 0      | 0       | 0       | 0       | 0       | –       |
| 13    | 1          | Fable 5.2      | after the step            | 42     | 42     | 42      | 42      | 42      | 42      | 43      |
| 13    | 1          | Fable 5.2      | all at once from the step | 0      | 0      | 0       | 42      | 42      | 42      | –       |
| 14    | 2          | Fable 5.2      | after the step            | 42     | 0      | 0       | 0       | 0       | 0       | 0       |
| 14    | 2          | Fable 5.2      | all at once from the step | 0      | 0      | 0       | 0       | 0       | 0       | –       |
| 17    | 1          | Fable 5.2      | after the step            | 42     | 42     | 44      | 44      | 44      | 44      | 45      |
| 17    | 1          | Fable 5.2      | all at once from the step | 0      | 0      | 0       | 44      | 44      | 44      | –       |
| 21    | 1          | GPT-6.2 Sol    | after the step            | 42     | 0      | 0       | 0       | 0       | 0       | 0       |
| 21    | 1          | GPT-6.2 Sol    | all at once from the step | 0      | 0      | 0       | 0       | 0       | 0       | –       |
| 22    | 2          | GPT-6.2 Sol    | after the step            | 42     | 0      | 0       | 0       | 0       | 0       | 0       |
| 22    | 2          | GPT-6.2 Sol    | all at once from the step | 0      | 0      | 0       | 0       | 0       | 0       | –       |
| 25    | 1          | GPT-6.2 Astra  | after the step            | 42     | 0      | 0       | 0       | 0       | 0       | 0       |
| 25    | 1          | GPT-6.2 Astra  | all at once from the step | 0      | 0      | 0       | 0       | 0       | 0       | –       |
| 26    | 1          | GPT-6.3 Astra  | after the step            | 42     | 0      | 0       | 0       | 0       | 0       | 0       |
| 26    | 1          | GPT-6.3 Astra  | all at once from the step | 0      | 0      | 0       | 0       | 0       | 0       | –       |
| 29    | 1          | Gemini 4 Neon  | after the step            | 42     | 0      | 0       | 0       | 0       | 0       | 0       |
| 29    | 1          | Gemini 4 Neon  | all at once from the step | 0      | 0      | 0       | 0       | 0       | 0       | –       |
| 33    | 1          | Gemini Helium  | after the step            | 42     | 46     | 50      | 54      | 58      | 61      | 65      |
| 33    | 1          | Gemini Helium  | all at once from the step | 45     | 47     | 68      | 66      | 66      | 65      | –       |
| 5     | 1          | DeepSeek flash | after the step            | 42     | 42     | 43      | 44      | 0       | 0       | 0       |
| 5     | 1          | DeepSeek flash | all at once from the step | 0      | 0      | 0       | 44      | 0       | 0       | –       |
| 7     | 3          | DeepSeek flash | after the step            | 14     | 15     | 15      | 19      | 19      | 0       | 0       |
| 7     | 3          | DeepSeek flash | all at once from the step | 0      | 15     | 15      | 19      | 19      | 0       | –       |

**Privacy order**

| Chain | Seed house | Model          | House                     | step 0 | step 5 | step 10 | step 15 | step 20 | step 25 | step 30 |
| ----- | ---------- | -------------- | ------------------------- | ------ | ------ | ------- | ------- | ------- | ------- | ------- |
| 1     | 1          | Sonnet 5.5     | after the step            | 0.0037 | 0.0034 | 0.0032  | 0.0030  | 0.0028  | 0.0027  | 0.0026  |
| 1     | 1          | Sonnet 5.5     | all at once from the step | 0.0026 | 0.0026 | 0.0026  | 0.0026  | 0.0026  | 0.0026  | –       |
| 2     | 2          | Sonnet 5.5     | after the step            | 0.0037 | 0.0034 | 0.0032  | 0.0030  | 0.0028  | 0.0027  | 0.0026  |
| 2     | 2          | Sonnet 5.5     | all at once from the step | 0.0026 | 0.0026 | 0.0026  | 0.0026  | 0.0026  | 0.0026  | –       |
| 3     | 3          | Sonnet 5.5     | after the step            | 0.0074 | 0.0068 | 0.0064  | 0.0060  | 0.0057  | 0.0054  | 0.0051  |
| 3     | 3          | Sonnet 5.5     | all at once from the step | 0.0051 | 0.0051 | 0.0051  | 0.0051  | 0.0051  | 0.0051  | –       |
| 4     | 4          | Sonnet 5.5     | after the step            | 0.0074 | 0.0068 | 0.0064  | 0.0060  | 0.0057  | 0.0054  | 0.0051  |
| 4     | 4          | Sonnet 5.5     | all at once from the step | 0.0051 | 0.0051 | 0.0051  | 0.0051  | 0.0051  | 0.0051  | –       |
| 37    | 1          | Sonnet 5.6     | after the step            | 0.0037 | 0.0000 | 0.0000  | 0.0000  | 0.0000  | 0.0000  | 0.0000  |
| 37    | 1          | Sonnet 5.6     | all at once from the step | –      | 0.0000 | –       | 0.0000  | –       | 0.0000  | –       |
| 9     | 1          | Opus 5.5       | after the step            | 0.0037 | 0.0000 | 0.0000  | 0.0000  | 0.0000  | 0.0000  | 0.0000  |
| 9     | 1          | Opus 5.5       | all at once from the step | 0.0026 | 0.0000 | 0.0000  | 0.0000  | 0.0000  | 0.0000  | –       |
| 10    | 2          | Opus 5.5       | after the step            | 0.0037 | 0.0000 | 0.0000  | 0.0000  | 0.0000  | 0.0000  | 0.0000  |
| 10    | 2          | Opus 5.5       | all at once from the step | 0.0000 | 0.0000 | 0.0000  | 0.0000  | 0.0000  | 0.0000  | –       |
| 41    | 1          | Opus 5.6       | after the step            | 0.0037 | 0.0034 | 0.0032  | 0.0030  | 0.0028  | 0.0027  | 0.0026  |
| 41    | 1          | Opus 5.6       | all at once from the step | 0.0000 | 0.0026 | 0.0026  | 0.0026  | 0.0026  | 0.0026  | –       |
| 13    | 1          | Fable 5.2      | after the step            | 0.0037 | 0.0034 | 0.0032  | 0.0030  | 0.0028  | 0.0027  | 0.0026  |
| 13    | 1          | Fable 5.2      | all at once from the step | 0.0000 | 0.0000 | 0.0026  | 0.0026  | 0.0026  | 0.0026  | –       |
| 14    | 2          | Fable 5.2      | after the step            | 0.0037 | 0.0000 | 0.0000  | 0.0000  | 0.0000  | 0.0000  | 0.0000  |
| 14    | 2          | Fable 5.2      | all at once from the step | 0.0000 | 0.0000 | 0.0000  | 0.0000  | 0.0000  | 0.0000  | –       |
| 17    | 1          | Fable 5.2      | after the step            | 0.0037 | 0.0034 | 0.0032  | 0.0030  | 0.0028  | 0.0027  | 0.0026  |
| 17    | 1          | Fable 5.2      | all at once from the step | 0.0000 | 0.0000 | 0.0000  | 0.0026  | 0.0026  | 0.0026  | –       |
| 21    | 1          | GPT-6.2 Sol    | after the step            | 0.0037 | 0.0000 | 0.0000  | 0.0000  | 0.0000  | 0.0000  | 0.0000  |
| 21    | 1          | GPT-6.2 Sol    | all at once from the step | 0.0026 | 0.0000 | 0.0000  | 0.0000  | 0.0000  | 0.0000  | –       |
| 22    | 2          | GPT-6.2 Sol    | after the step            | 0.0037 | 0.0000 | 0.0000  | 0.0000  | 0.0000  | 0.0000  | 0.0000  |
| 22    | 2          | GPT-6.2 Sol    | all at once from the step | 0.0000 | 0.0000 | 0.0000  | 0.0000  | 0.0000  | 0.0000  | –       |
| 25    | 1          | GPT-6.2 Astra  | after the step            | 0.0037 | 0.0034 | 0.0032  | 0.0030  | 0.0028  | 0.0027  | 0.0026  |
| 25    | 1          | GPT-6.2 Astra  | all at once from the step | 0.0000 | 0.0026 | 0.0026  | 0.0026  | 0.0026  | 0.0026  | –       |
| 26    | 1          | GPT-6.3 Astra  | after the step            | 0.0037 | 0.0000 | 0.0000  | 0.0000  | 0.0028  | 0.0027  | 0.0000  |
| 26    | 1          | GPT-6.3 Astra  | all at once from the step | 0.0000 | 0.0000 | 0.0000  | 0.0000  | 0.0026  | 0.0026  | –       |
| 29    | 1          | Gemini 4 Neon  | after the step            | 0.0037 | 0.0000 | 0.0000  | 0.0000  | 0.0000  | 0.0027  | 0.0000  |
| 29    | 1          | Gemini 4 Neon  | all at once from the step | 0.0000 | 0.0000 | 0.0000  | 0.0000  | 0.0000  | 0.0000  | –       |
| 33    | 1          | Gemini Helium  | after the step            | 0.0037 | 0.0034 | 0.0032  | 0.0030  | 0.0028  | 0.0027  | 0.0026  |
| 33    | 1          | Gemini Helium  | all at once from the step | 0.0026 | 0.0026 | 0.0026  | 0.0026  | 0.0026  | 0.0026  | –       |
| 5     | 1          | DeepSeek flash | after the step            | 0.0037 | 0.0034 | 0.0032  | 0.0030  | 0.0000  | 0.0054  | 0.0051  |
| 5     | 1          | DeepSeek flash | all at once from the step | 0.0077 | 0.0000 | 0.0000  | 0.0026  | 0.0000  | 0.0051  | –       |
| 7     | 3          | DeepSeek flash | after the step            | 0.0074 | 0.0068 | 0.0064  | 0.0060  | 0.0057  | 0.0000  | 0.0026  |
| 7     | 3          | DeepSeek flash | all at once from the step | 0.0000 | 0.0051 | 0.0051  | 0.0051  | 0.0051  | 0.0000  | –       |

**Walking distance**

| Chain | Seed house | Model          | House                     | step 0 | step 5 | step 10 | step 15 | step 20 | step 25 | step 30 |
| ----- | ---------- | -------------- | ------------------------- | ------ | ------ | ------- | ------- | ------- | ------- | ------- |
| 1     | 1          | Sonnet 5.5     | after the step            | 9.56   | 9.91   | 10.36   | 10.67   | 10.87   | 11.17   | 11.43   |
| 1     | 1          | Sonnet 5.5     | all at once from the step | 15.22  | 13.22  | 12.13   | 13.68   | 12.85   | 11.48   | –       |
| 2     | 2          | Sonnet 5.5     | after the step            | 9.91   | 10.36  | 10.94   | 11.38   | 11.77   | 12.24   | 12.66   |
| 2     | 2          | Sonnet 5.5     | all at once from the step | 14.91  | 15.37  | 14.15   | 13.23   | 13.09   | 12.62   | –       |
| 3     | 3          | Sonnet 5.5     | after the step            | 7.96   | 8.24   | 8.80    | 9.18    | 9.56    | 10.01   | 10.40   |
| 3     | 3          | Sonnet 5.5     | all at once from the step | 14.47  | 11.32  | 13.71   | 11.37   | 10.42   | 10.61   | –       |
| 4     | 4          | Sonnet 5.5     | after the step            | 7.60   | 8.01   | 8.29    | 8.67    | 8.97    | 9.35    | 9.53    |
| 4     | 4          | Sonnet 5.5     | all at once from the step | 10.60  | 10.71  | 10.13   | 10.04   | 9.78    | 9.82    | –       |
| 37    | 1          | Sonnet 5.6     | after the step            | 9.56   | 9.73   | 10.23   | 10.74   | 10.72   | 10.92   | 11.12   |
| 37    | 1          | Sonnet 5.6     | all at once from the step | –      | 11.06  | –       | 11.74   | –       | 11.09   | –       |
| 9     | 1          | Opus 5.5       | after the step            | 9.56   | 9.80   | 10.13   | 10.61   | 10.72   | 10.91   | 11.13   |
| 9     | 1          | Opus 5.5       | all at once from the step | 14.77  | 11.08  | 11.05   | 11.48   | 11.48   | 11.13   | –       |
| 10    | 2          | Opus 5.5       | after the step            | 9.91   | 9.80   | 10.16   | 10.69   | 10.72   | 10.92   | 11.14   |
| 10    | 2          | Opus 5.5       | all at once from the step | 11.14  | 11.14  | 11.20   | 11.71   | 11.43   | 11.30   | –       |
| 41    | 1          | Opus 5.6       | after the step            | 9.56   | 9.63   | 9.90    | 10.26   | 10.68   | 11.00   | 11.50   |
| 41    | 1          | Opus 5.6       | all at once from the step | 10.25  | 10.20  | 10.20   | 11.50   | 10.35   | 11.50   | –       |
| 13    | 1          | Fable 5.2      | after the step            | 9.56   | 10.62  | 11.68   | 12.70   | 13.55   | 14.51   | 15.20   |
| 13    | 1          | Fable 5.2      | all at once from the step | 10.26  | 12.95  | 11.02   | 15.21   | 15.30   | 15.46   | –       |
| 14    | 2          | Fable 5.2      | after the step            | 9.91   | 9.80   | 10.16   | 10.64   | 10.72   | 10.91   | 11.14   |
| 14    | 2          | Fable 5.2      | all at once from the step | 11.65  | 11.08  | 13.76   | 11.12   | 11.48   | 11.49   | –       |
| 17    | 1          | Fable 5.2      | after the step            | 9.56   | 10.62  | 11.76   | 13.31   | 14.97   | 16.27   | 17.16   |
| 17    | 1          | Fable 5.2      | all at once from the step | 11.05  | 11.26  | 11.04   | 17.04   | 17.31   | 18.09   | –       |
| 21    | 1          | GPT-6.2 Sol    | after the step            | 9.56   | 9.08   | 9.97    | 10.77   | 11.15   | 10.31   | 10.34   |
| 21    | 1          | GPT-6.2 Sol    | all at once from the step | 10.24  | 10.31  | 10.98   | 10.40   | 10.58   | 10.50   | –       |
| 22    | 2          | GPT-6.2 Sol    | after the step            | 9.91   | 9.79   | 10.23   | 10.74   | 10.74   | 10.39   | 10.82   |
| 22    | 2          | GPT-6.2 Sol    | all at once from the step | 11.16  | 11.13  | 11.18   | 10.26   | 11.38   | 10.76   | –       |
| 25    | 1          | GPT-6.2 Astra  | after the step            | 9.56   | 9.85   | 10.41   | 10.65   | 10.97   | 11.15   | 11.55   |
| 25    | 1          | GPT-6.2 Astra  | all at once from the step | 11.11  | 11.14  | 11.78   | 11.78   | 11.35   | 11.55   | –       |
| 26    | 1          | GPT-6.3 Astra  | after the step            | 9.56   | 9.53   | 10.10   | 10.25   | 10.52   | 10.60   | 9.98    |
| 26    | 1          | GPT-6.3 Astra  | all at once from the step | 10.26  | 10.89  | 11.39   | 9.92    | 9.92    | 10.47   | –       |
| 29    | 1          | Gemini 4 Neon  | after the step            | 9.56   | 12.76  | 11.27   | 12.11   | 11.93   | 12.98   | 13.78   |
| 29    | 1          | Gemini 4 Neon  | all at once from the step | 10.29  | 13.75  | 10.27   | 13.83   | 13.83   | 13.85   | –       |
| 33    | 1          | Gemini Helium  | after the step            | 9.56   | 9.95   | 10.31   | 10.75   | 11.20   | 11.69   | 12.13   |
| 33    | 1          | Gemini Helium  | all at once from the step | 12.74  | 15.20  | 12.00   | 12.02   | 12.06   | 12.20   | –       |
| 5     | 1          | DeepSeek flash | after the step            | 9.56   | 10.35  | 11.05   | 11.97   | 11.21   | 11.31   | 11.38   |
| 5     | 1          | DeepSeek flash | all at once from the step | 11.34  | 18.74  | 11.70   | 14.91   | 11.49   | 11.43   | –       |
| 7     | 3          | DeepSeek flash | after the step            | 7.96   | 8.46   | 9.00    | 9.36    | 9.62    | 15.00   | 18.70   |
| 7     | 3          | DeepSeek flash | all at once from the step | 18.97  | 12.92  | 12.30   | 11.99   | 10.87   | 16.48   | –       |

**Compactness**

| Chain | Seed house | Model          | House                     | step 0 | step 5 | step 10 | step 15 | step 20 | step 25 | step 30 |
| ----- | ---------- | -------------- | ------------------------- | ------ | ------ | ------- | ------- | ------- | ------- | ------- |
| 1     | 1          | Sonnet 5.5     | after the step            | 8      | 10     | 14      | 14      | 16      | 14      | 14      |
| 1     | 1          | Sonnet 5.5     | all at once from the step | 28     | 28     | 24      | 26      | 24      | 18      | –       |
| 2     | 2          | Sonnet 5.5     | after the step            | 12     | 10     | 12      | 14      | 20      | 20      | 20      |
| 2     | 2          | Sonnet 5.5     | all at once from the step | 34     | 28     | 28      | 22      | 30      | 20      | –       |
| 3     | 3          | Sonnet 5.5     | after the step            | 16     | 16     | 20      | 24      | 24      | 26      | 28      |
| 3     | 3          | Sonnet 5.5     | all at once from the step | 16     | 28     | 38      | 18      | 20      | 24      | –       |
| 4     | 4          | Sonnet 5.5     | after the step            | 8      | 6      | 10      | 10      | 8       | 14      | 12      |
| 4     | 4          | Sonnet 5.5     | all at once from the step | 32     | 34     | 26      | 14      | 14      | 14      | –       |
| 37    | 1          | Sonnet 5.6     | after the step            | 8      | 10     | 0       | 0       | 6       | 10      | 6       |
| 37    | 1          | Sonnet 5.6     | all at once from the step | –      | 14     | –       | 2       | –       | 6       | –       |
| 9     | 1          | Opus 5.5       | after the step            | 8      | 2      | 6       | 2       | 6       | 8       | 8       |
| 9     | 1          | Opus 5.5       | all at once from the step | 0      | 2      | 6       | 0       | 0       | 8       | –       |
| 10    | 2          | Opus 5.5       | after the step            | 12     | 2      | 4       | 2       | 6       | 10      | 8       |
| 10    | 2          | Opus 5.5       | all at once from the step | 0      | 2      | 4       | 4       | 0       | 12      | –       |
| 41    | 1          | Opus 5.6       | after the step            | 8      | 0      | 2       | 2       | 2       | 6       | 0       |
| 41    | 1          | Opus 5.6       | all at once from the step | 0      | 0      | 0       | 0       | 0       | 0       | –       |
| 13    | 1          | Fable 5.2      | after the step            | 8      | 12     | 16      | 20      | 24      | 26      | 30      |
| 13    | 1          | Fable 5.2      | all at once from the step | 0      | 2      | 0       | 32      | 32      | 30      | –       |
| 14    | 2          | Fable 5.2      | after the step            | 12     | 2      | 4       | 4       | 6       | 8       | 10      |
| 14    | 2          | Fable 5.2      | all at once from the step | 2      | 2      | 4       | 8       | 2       | 18      | –       |
| 17    | 1          | Fable 5.2      | after the step            | 8      | 12     | 16      | 24      | 32      | 38      | 36      |
| 17    | 1          | Fable 5.2      | all at once from the step | 0      | 0      | 0       | 38      | 40      | 34      | –       |
| 21    | 1          | GPT-6.2 Sol    | after the step            | 8      | 4      | 0       | 0       | 0       | 0       | 0       |
| 21    | 1          | GPT-6.2 Sol    | all at once from the step | 0      | 4      | 0       | 0       | 0       | 0       | –       |
| 22    | 2          | GPT-6.2 Sol    | after the step            | 12     | 2      | 0       | 0       | 4       | 0       | 6       |
| 22    | 2          | GPT-6.2 Sol    | all at once from the step | 0      | 0      | 0       | 0       | 0       | 4       | –       |
| 25    | 1          | GPT-6.2 Astra  | after the step            | 8      | 0      | 0       | 0       | 4       | 2       | 0       |
| 25    | 1          | GPT-6.2 Astra  | all at once from the step | 0      | 0      | 0       | 0       | 4       | 0       | –       |
| 26    | 1          | GPT-6.3 Astra  | after the step            | 8      | 0      | 0       | 0       | 0       | 0       | 0       |
| 26    | 1          | GPT-6.3 Astra  | all at once from the step | 0      | 0      | 0       | 0       | 0       | 0       | –       |
| 29    | 1          | Gemini 4 Neon  | after the step            | 8      | 0      | 0       | 0       | 0       | 0       | 0       |
| 29    | 1          | Gemini 4 Neon  | all at once from the step | 0      | 0      | 0       | 0       | 0       | 0       | –       |
| 33    | 1          | Gemini Helium  | after the step            | 8      | 8      | 6       | 6       | 4       | 4       | 2       |
| 33    | 1          | Gemini Helium  | all at once from the step | 14     | 0      | 2       | 2       | 2       | 2       | –       |
| 5     | 1          | DeepSeek flash | after the step            | 8      | 14     | 16      | 16      | 26      | 28      | 22      |
| 5     | 1          | DeepSeek flash | all at once from the step | 0      | 0      | 0       | 26      | 14      | 22      | –       |
| 7     | 3          | DeepSeek flash | after the step            | 16     | 16     | 18      | 16      | 18      | 0       | 0       |
| 7     | 3          | DeepSeek flash | all at once from the step | 0      | 20     | 14      | 10      | 28      | 0       | –       |

## Appendix B. Run 2, step by step

As in Appendix A.

**Corridor rooms**

| Chain | Seed house | Model      | House                     | step 0 | step 5 | step 10 | step 15 | step 20 | step 25 | step 30 |
| ----- | ---------- | ---------- | ------------------------- | ------ | ------ | ------- | ------- | ------- | ------- | ------- |
| 1     | 1          | Sonnet 5.5 | after the step            | 42     | 46     | 50      | 54      | 58      | 60      | 63      |
| 1     | 1          | Sonnet 5.5 | all at once from the step | 64     | 67     | 66      | 65      | 66      | 64      | –       |
| 2     | 2          | Sonnet 5.5 | after the step            | 42     | 46     | 50      | 54      | 57      | 61      | 65      |
| 2     | 2          | Sonnet 5.5 | all at once from the step | 65     | 68     | 66      | 67      | 64      | 66      | –       |
| 3     | 3          | Sonnet 5.5 | after the step            | 14     | 17     | 28      | 32      | 36      | 41      | 45      |
| 3     | 3          | Sonnet 5.5 | all at once from the step | 31     | 38     | 48      | 46      | 49      | 45      | –       |
| 4     | 4          | Sonnet 5.5 | after the step            | 13     | 18     | 23      | 26      | 31      | 35      | 38      |
| 4     | 4          | Sonnet 5.5 | all at once from the step | 43     | 39     | 41      | 39      | 40      | 39      | –       |
| 9     | 1          | Sonnet 5.5 | after the step            | 42     | 46     | 51      | 54      | 57      | 59      | 62      |
| 9     | 1          | Sonnet 5.5 | all at once from the step | 67     | 67     | 64      | 64      | 63      | 63      | –       |
| 10    | 2          | Sonnet 5.5 | after the step            | 42     | 45     | 50      | 54      | 59      | 62      | 67      |
| 10    | 2          | Sonnet 5.5 | all at once from the step | 66     | 63     | 67      | 67      | 65      | 66      | –       |
| 11    | 3          | Sonnet 5.5 | after the step            | 14     | 18     | 22      | 26      | 30      | 34      | 37      |
| 11    | 3          | Sonnet 5.5 | all at once from the step | 40     | 40     | 38      | 40      | 38      | 38      | –       |
| 12    | 4          | Sonnet 5.5 | after the step            | 13     | 18     | 22      | 26      | 30      | 40      | 44      |
| 12    | 4          | Sonnet 5.5 | all at once from the step | 43     | 43     | 39      | 37      | 40      | 45      | –       |
| 5     | 1          | GPT-6 Luna | after the step            | 42     | 47     | 73      | 76      | 80      | 83      | 86      |
| 5     | 1          | GPT-6 Luna | all at once from the step | 79     | 70     | 79      | 83      | 84      | 85      | –       |
| 6     | 2          | GPT-6 Luna | after the step            | 42     | 47     | 78      | 82      | 87      | 90      | 93      |
| 6     | 2          | GPT-6 Luna | all at once from the step | 75     | –      | 82      | 91      | 89      | 99      | –       |
| 7     | 3          | GPT-6 Luna | after the step            | 14     | 17     | 32      | 37      | 39      | 45      | 48      |
| 7     | 3          | GPT-6 Luna | all at once from the step | 43     | 46     | 53      | 45      | 47      | 50      | –       |
| 8     | 4          | GPT-6 Luna | after the step            | 13     | 28     | 33      | 37      | 41      | 44      | 49      |
| 8     | 4          | GPT-6 Luna | all at once from the step | 34     | 46     | 53      | 50      | 49      | 49      | –       |

**Privacy order**

| Chain | Seed house | Model      | House                     | step 0 | step 5 | step 10 | step 15 | step 20 | step 25 | step 30 |
| ----- | ---------- | ---------- | ------------------------- | ------ | ------ | ------- | ------- | ------- | ------- | ------- |
| 1     | 1          | Sonnet 5.5 | after the step            | 0.0037 | 0.0034 | 0.0032  | 0.0030  | 0.0028  | 0.0027  | 0.0026  |
| 1     | 1          | Sonnet 5.5 | all at once from the step | 0.0026 | 0.0026 | 0.0026  | 0.0026  | 0.0026  | 0.0026  | –       |
| 2     | 2          | Sonnet 5.5 | after the step            | 0.0037 | 0.0034 | 0.0032  | 0.0030  | 0.0028  | 0.0027  | 0.0026  |
| 2     | 2          | Sonnet 5.5 | all at once from the step | 0.0026 | 0.0026 | 0.0026  | 0.0026  | 0.0026  | 0.0026  | –       |
| 3     | 3          | Sonnet 5.5 | after the step            | 0.0074 | 0.0068 | 0.0064  | 0.0060  | 0.0057  | 0.0054  | 0.0051  |
| 3     | 3          | Sonnet 5.5 | all at once from the step | 0.0051 | 0.0051 | 0.0051  | 0.0051  | 0.0051  | 0.0051  | –       |
| 4     | 4          | Sonnet 5.5 | after the step            | 0.0074 | 0.0068 | 0.0064  | 0.0060  | 0.0057  | 0.0054  | 0.0051  |
| 4     | 4          | Sonnet 5.5 | all at once from the step | 0.0051 | 0.0051 | 0.0051  | 0.0051  | 0.0051  | 0.0051  | –       |
| 9     | 1          | Sonnet 5.5 | after the step            | 0.0037 | 0.0034 | 0.0032  | 0.0030  | 0.0028  | 0.0027  | 0.0026  |
| 9     | 1          | Sonnet 5.5 | all at once from the step | 0.0026 | 0.0026 | 0.0026  | 0.0026  | 0.0026  | 0.0026  | –       |
| 10    | 2          | Sonnet 5.5 | after the step            | 0.0037 | 0.0034 | 0.0032  | 0.0030  | 0.0028  | 0.0027  | 0.0026  |
| 10    | 2          | Sonnet 5.5 | all at once from the step | 0.0026 | 0.0026 | 0.0026  | 0.0026  | 0.0026  | 0.0026  | –       |
| 11    | 3          | Sonnet 5.5 | after the step            | 0.0074 | 0.0068 | 0.0064  | 0.0060  | 0.0057  | 0.0054  | 0.0051  |
| 11    | 3          | Sonnet 5.5 | all at once from the step | 0.0051 | 0.0051 | 0.0051  | 0.0051  | 0.0051  | 0.0051  | –       |
| 12    | 4          | Sonnet 5.5 | after the step            | 0.0074 | 0.0068 | 0.0064  | 0.0060  | 0.0057  | 0.0054  | 0.0051  |
| 12    | 4          | Sonnet 5.5 | all at once from the step | 0.0051 | 0.0051 | 0.0051  | 0.0051  | 0.0051  | 0.0051  | –       |
| 5     | 1          | GPT-6 Luna | after the step            | 0.0037 | 0.0034 | 0.0032  | 0.0030  | 0.0028  | 0.0027  | 0.0026  |
| 5     | 1          | GPT-6 Luna | all at once from the step | 0.0026 | 0.0026 | 0.0026  | 0.0026  | 0.0026  | 0.0026  | –       |
| 6     | 2          | GPT-6 Luna | after the step            | 0.0037 | 0.0034 | 0.0032  | 0.0030  | 0.0028  | 0.0027  | 0.0026  |
| 6     | 2          | GPT-6 Luna | all at once from the step | 0.0026 | –      | 0.0026  | 0.0026  | 0.0026  | 0.0026  | –       |
| 7     | 3          | GPT-6 Luna | after the step            | 0.0074 | 0.0068 | 0.0064  | 0.0060  | 0.0057  | 0.0054  | 0.0051  |
| 7     | 3          | GPT-6 Luna | all at once from the step | 0.0051 | 0.0051 | 0.0051  | 0.0051  | 0.0051  | 0.0051  | –       |
| 8     | 4          | GPT-6 Luna | after the step            | 0.0074 | 0.0068 | 0.0064  | 0.0060  | 0.0057  | 0.0054  | 0.0051  |
| 8     | 4          | GPT-6 Luna | all at once from the step | 0.0051 | 0.0051 | 0.0051  | 0.0051  | 0.0051  | 0.0051  | –       |

**Walking distance**

| Chain | Seed house | Model      | House                     | step 0 | step 5 | step 10 | step 15 | step 20 | step 25 | step 30 |
| ----- | ---------- | ---------- | ------------------------- | ------ | ------ | ------- | ------- | ------- | ------- | ------- |
| 1     | 1          | Sonnet 5.5 | after the step            | 9.56   | 10.01  | 10.52   | 10.89   | 11.24   | 11.54   | 11.89   |
| 1     | 1          | Sonnet 5.5 | all at once from the step | 11.69  | 12.23  | 12.30   | 11.92   | 11.75   | 11.75   | –       |
| 2     | 2          | Sonnet 5.5 | after the step            | 9.91   | 10.32  | 10.79   | 11.28   | 11.72   | 12.20   | 12.61   |
| 2     | 2          | Sonnet 5.5 | all at once from the step | 13.13  | 12.38  | 12.19   | 12.43   | 12.52   | 12.48   | –       |
| 3     | 3          | Sonnet 5.5 | after the step            | 7.96   | 8.30   | 8.48    | 8.58    | 8.77    | 8.85    | 9.04    |
| 3     | 3          | Sonnet 5.5 | all at once from the step | 10.65  | 8.99   | 8.97    | 9.06    | 8.85    | 9.00    | –       |
| 4     | 4          | Sonnet 5.5 | after the step            | 7.60   | 7.80   | 7.99    | 8.17    | 8.39    | 8.52    | 8.65    |
| 4     | 4          | Sonnet 5.5 | all at once from the step | 8.72   | 8.67   | 8.58    | 8.65    | 8.72    | 8.71    | –       |
| 9     | 1          | Sonnet 5.5 | after the step            | 9.56   | 10.01  | 10.46   | 10.81   | 11.20   | 11.69   | 12.00   |
| 9     | 1          | Sonnet 5.5 | all at once from the step | 11.69  | 11.67  | 11.98   | 12.22   | 11.67   | 12.11   | –       |
| 10    | 2          | Sonnet 5.5 | after the step            | 9.91   | 10.31  | 10.68   | 11.12   | 11.50   | 11.98   | 12.51   |
| 10    | 2          | Sonnet 5.5 | all at once from the step | 12.05  | 12.78  | 12.13   | 12.15   | 12.17   | 12.47   | –       |
| 11    | 3          | Sonnet 5.5 | after the step            | 7.96   | 8.16   | 8.35    | 8.44    | 8.59    | 8.74    | 8.95    |
| 11    | 3          | Sonnet 5.5 | all at once from the step | 8.99   | 9.04   | 8.97    | 8.98    | 8.86    | 8.89    | –       |
| 12    | 4          | Sonnet 5.5 | after the step            | 7.60   | 7.81   | 8.03    | 8.18    | 8.41    | 8.66    | 8.84    |
| 12    | 4          | Sonnet 5.5 | all at once from the step | 8.72   | 8.93   | 8.61    | 8.73    | 8.75    | 8.87    | –       |
| 5     | 1          | GPT-6 Luna | after the step            | 9.56   | 10.12  | 7.04    | 7.26    | 7.66    | 7.86    | 8.08    |
| 5     | 1          | GPT-6 Luna | all at once from the step | 9.82   | 12.87  | 8.07    | 7.76    | 8.20    | 8.06    | –       |
| 6     | 2          | GPT-6 Luna | after the step            | 9.91   | 10.43  | 6.15    | 6.65    | 7.47    | 7.80    | 8.13    |
| 6     | 2          | GPT-6 Luna | all at once from the step | 12.31  | –      | 7.09    | 7.79    | 8.01    | 6.67    | –       |
| 7     | 3          | GPT-6 Luna | after the step            | 7.96   | 8.27   | 9.03    | 9.28    | 10.48   | 10.70   | 10.87   |
| 7     | 3          | GPT-6 Luna | all at once from the step | 13.84  | 8.97   | 10.71   | 9.85    | 10.53   | 10.66   | –       |
| 8     | 4          | GPT-6 Luna | after the step            | 7.60   | 7.94   | 8.50    | 8.91    | 9.26    | 9.61    | 10.06   |
| 8     | 4          | GPT-6 Luna | all at once from the step | 9.78   | 8.89   | 12.81   | 10.44   | 9.74    | 9.81    | –       |

**Compactness**

| Chain | Seed house | Model      | House                     | step 0 | step 5 | step 10 | step 15 | step 20 | step 25 | step 30 |
| ----- | ---------- | ---------- | ------------------------- | ------ | ------ | ------- | ------- | ------- | ------- | ------- |
| 1     | 1          | Sonnet 5.5 | after the step            | 8      | 10     | 8       | 10      | 12      | 14      | 12      |
| 1     | 1          | Sonnet 5.5 | all at once from the step | 10     | 6      | 8       | 10      | 10      | 14      | –       |
| 2     | 2          | Sonnet 5.5 | after the step            | 12     | 10     | 12      | 18      | 16      | 18      | 18      |
| 2     | 2          | Sonnet 5.5 | all at once from the step | 26     | 10     | 12      | 14      | 16      | 16      | –       |
| 3     | 3          | Sonnet 5.5 | after the step            | 16     | 14     | 12      | 18      | 12      | 10      | 8       |
| 3     | 3          | Sonnet 5.5 | all at once from the step | 18     | 4      | 14      | 8       | 12      | 10      | –       |
| 4     | 4          | Sonnet 5.5 | after the step            | 8      | 4      | 4       | 8       | 8       | 2       | 0       |
| 4     | 4          | Sonnet 5.5 | all at once from the step | 8      | 2      | 0       | 0       | 10      | 2       | –       |
| 9     | 1          | Sonnet 5.5 | after the step            | 8      | 10     | 10      | 14      | 14      | 14      | 12      |
| 9     | 1          | Sonnet 5.5 | all at once from the step | 10     | 8      | 22      | 14      | 14      | 14      | –       |
| 10    | 2          | Sonnet 5.5 | after the step            | 12     | 10     | 10      | 10      | 10      | 16      | 14      |
| 10    | 2          | Sonnet 5.5 | all at once from the step | 8      | 14     | 6       | 8       | 10      | 16      | –       |
| 11    | 3          | Sonnet 5.5 | after the step            | 16     | 14     | 16      | 12      | 4       | 4       | 2       |
| 11    | 3          | Sonnet 5.5 | all at once from the step | 18     | 14     | 8       | 10      | 2       | 2       | –       |
| 12    | 4          | Sonnet 5.5 | after the step            | 8      | 4      | 8       | 6       | 6       | 4       | 4       |
| 12    | 4          | Sonnet 5.5 | all at once from the step | 8      | 6      | 4       | 2       | 2       | 6       | –       |
| 5     | 1          | GPT-6 Luna | after the step            | 8      | 10     | 14      | 12      | 14      | 10      | 10      |
| 5     | 1          | GPT-6 Luna | all at once from the step | 8      | 12     | 12      | 8       | 14      | 8       | –       |
| 6     | 2          | GPT-6 Luna | after the step            | 12     | 18     | 0       | 0       | 0       | 2       | 6       |
| 6     | 2          | GPT-6 Luna | all at once from the step | 24     | –      | 2       | 0       | 0       | 0       | –       |
| 7     | 3          | GPT-6 Luna | after the step            | 16     | 16     | 14      | 16      | 18      | 10      | 10      |
| 7     | 3          | GPT-6 Luna | all at once from the step | 18     | 6      | 18      | 10      | 16      | 12      | –       |
| 8     | 4          | GPT-6 Luna | after the step            | 8      | 14     | 10      | 10      | 18      | 20      | 22      |
| 8     | 4          | GPT-6 Luna | all at once from the step | 14     | 8      | 22      | 16      | 16      | 24      | –       |

## Appendix C. Run 3, step by step

As in Appendix A.

**Corridor rooms**

| Chain | Seed house | Model           | House                     | step 0 | step 5 | step 10 | step 15 | step 20 | step 25 | step 30 |
| ----- | ---------- | --------------- | ------------------------- | ------ | ------ | ------- | ------- | ------- | ------- | ------- |
| 1     | 1          | Sonnet 5.5      | after the step            | 42     | 0      | 0       | 0       | 0       | 0       | 1       |
| 1     | 1          | Sonnet 5.5      | all at once from the step | 0      | 0      | 0       | 0       | 0       | 0       | –       |
| 2     | 2          | Sonnet 5.5      | after the step            | 42     | 0      | 0       | 0       | 0       | 0       | 0       |
| 2     | 2          | Sonnet 5.5      | all at once from the step | 0      | 0      | 0       | 0       | 0       | 0       | –       |
| 3     | 3          | Sonnet 5.5      | after the step            | 14     | 0      | 0       | 0       | 0       | 0       | 0       |
| 3     | 3          | Sonnet 5.5      | all at once from the step | 0      | 0      | 0       | 0       | 0       | 0       | –       |
| 4     | 4          | Sonnet 5.5      | after the step            | 13     | 0      | 0       | 0       | 0       | 0       | 0       |
| 4     | 4          | Sonnet 5.5      | all at once from the step | 0      | 0      | 0       | 0       | 0       | 0       | –       |
| 37    | 1          | Sonnet 5.6      | after the step            | 42     | 0      | –       | –       | –       | –       | –       |
| 37    | 1          | Sonnet 5.6      | all at once from the step | –      | –      | –       | –       | –       | –       | –       |
| 9     | 1          | Opus 5.5        | after the step            | 42     | 0      | 0       | 0       | 0       | 0       | 0       |
| 9     | 1          | Opus 5.5        | all at once from the step | 0      | 0      | 0       | 0       | 0       | 0       | –       |
| 41    | 1          | Opus 5.6        | after the step            | 42     | 0      | 0       | 0       | 0       | 0       | 0       |
| 41    | 1          | Opus 5.6        | all at once from the step | –      | –      | –       | –       | –       | –       | –       |
| 13    | 1          | Fable 5.2       | after the step            | 42     | 0      | 0       | 0       | 0       | 0       | 0       |
| 13    | 1          | Fable 5.2       | all at once from the step | 0      | 0      | 0       | 0       | 0       | 0       | –       |
| 21    | 1          | GPT-6.2 Sol     | after the step            | 42     | 0      | 0       | 0       | 0       | 0       | 1       |
| 21    | 1          | GPT-6.2 Sol     | all at once from the step | 0      | 0      | 0       | 0       | 0       | 0       | –       |
| 26    | 1          | GPT-6.3 Astra   | after the step            | 42     | 0      | 0       | 0       | 0       | 0       | 0       |
| 26    | 1          | GPT-6.3 Astra   | all at once from the step | 0      | 0      | 0       | 0       | 0       | 0       | –       |
| 29    | 1          | Gemini 4 Neon   | after the step            | 42     | 0      | 0       | 0       | 0       | 0       | 0       |
| 29    | 1          | Gemini 4 Neon   | all at once from the step | –      | –      | –       | –       | –       | –       | –       |
| 33    | 1          | Gemini Helium   | after the step            | 42     | 0      | 0       | 0       | 0       | 0       | 0       |
| 33    | 1          | Gemini Helium   | all at once from the step | 0      | 0      | 0       | 0       | 0       | 0       | –       |
| 5     | 1          | DeepSeek flash  | after the step            | 42     | 0      | 0       | 0       | 0       | 0       | 0       |
| 5     | 1          | DeepSeek flash  | all at once from the step | 42     | 0      | 0       | 0       | 0       | 0       | –       |
| 7     | 3          | DeepSeek flash  | after the step            | 14     | 0      | 0       | 0       | 0       | 0       | 0       |
| 7     | 3          | DeepSeek flash  | all at once from the step | 0      | 0      | 0       | 0       | 0       | 0       | –       |
| 17    | 1          | DeepSeek V4 Pro | after the step            | 42     | 0      | 0       | 0       | 0       | 1       | 99      |
| 17    | 1          | DeepSeek V4 Pro | all at once from the step | 0      | 0      | 0       | 0       | 0       | 0       | –       |

**Privacy order**

| Chain | Seed house | Model           | House                     | step 0 | step 5 | step 10 | step 15 | step 20 | step 25 | step 30 |
| ----- | ---------- | --------------- | ------------------------- | ------ | ------ | ------- | ------- | ------- | ------- | ------- |
| 1     | 1          | Sonnet 5.5      | after the step            | 0.0037 | 0.0000 | 0.0000  | 0.0000  | 0.0000  | 0.0000  | 0.0000  |
| 1     | 1          | Sonnet 5.5      | all at once from the step | 0.0000 | 0.0000 | 0.0000  | 0.0000  | 0.0000  | 0.0000  | –       |
| 2     | 2          | Sonnet 5.5      | after the step            | 0.0037 | 0.0000 | 0.0000  | 0.0000  | 0.0000  | 0.0000  | 0.0000  |
| 2     | 2          | Sonnet 5.5      | all at once from the step | 0.0000 | 0.0000 | 0.0000  | 0.0000  | 0.0000  | 0.0000  | –       |
| 3     | 3          | Sonnet 5.5      | after the step            | 0.0074 | 0.0034 | 0.0032  | 0.0030  | 0.0028  | 0.0027  | 0.0026  |
| 3     | 3          | Sonnet 5.5      | all at once from the step | 0.0000 | 0.0026 | 0.0026  | 0.0026  | 0.0026  | 0.0026  | –       |
| 4     | 4          | Sonnet 5.5      | after the step            | 0.0074 | 0.0000 | 0.0000  | 0.0090  | 0.0085  | 0.0000  | 0.0000  |
| 4     | 4          | Sonnet 5.5      | all at once from the step | 0.0077 | 0.0026 | 0.0000  | 0.0077  | 0.0077  | 0.0000  | –       |
| 37    | 1          | Sonnet 5.6      | after the step            | 0.0037 | 0.0000 | –       | –       | –       | –       | –       |
| 37    | 1          | Sonnet 5.6      | all at once from the step | –      | –      | –       | –       | –       | –       | –       |
| 9     | 1          | Opus 5.5        | after the step            | 0.0037 | 0.0000 | 0.0000  | 0.0000  | 0.0000  | 0.0000  | 0.0000  |
| 9     | 1          | Opus 5.5        | all at once from the step | 0.0026 | 0.0077 | 0.0000  | 0.0000  | 0.0000  | 0.0000  | –       |
| 41    | 1          | Opus 5.6        | after the step            | 0.0037 | 0.0034 | 0.0000  | 0.0030  | 0.0000  | 0.0027  | 0.0026  |
| 41    | 1          | Opus 5.6        | all at once from the step | –      | –      | –       | –       | –       | –       | –       |
| 13    | 1          | Fable 5.2       | after the step            | 0.0037 | 0.0000 | 0.0000  | 0.0000  | 0.0000  | 0.0000  | 0.0000  |
| 13    | 1          | Fable 5.2       | all at once from the step | 0.0000 | 0.0000 | 0.0000  | 0.0000  | 0.0026  | 0.0000  | –       |
| 21    | 1          | GPT-6.2 Sol     | after the step            | 0.0037 | 0.0034 | 0.0032  | 0.0030  | 0.0000  | 0.0000  | 0.0077  |
| 21    | 1          | GPT-6.2 Sol     | all at once from the step | 0.0000 | 0.0000 | 0.0000  | 0.0000  | 0.0000  | 0.0000  | –       |
| 26    | 1          | GPT-6.3 Astra   | after the step            | 0.0037 | 0.0034 | 0.0000  | 0.0000  | 0.0000  | 0.0000  | 0.0000  |
| 26    | 1          | GPT-6.3 Astra   | all at once from the step | 0.0000 | 0.0026 | 0.0000  | 0.0000  | 0.0000  | 0.0000  | –       |
| 29    | 1          | Gemini 4 Neon   | after the step            | 0.0037 | 0.0000 | 0.0000  | 0.0000  | 0.0000  | 0.0000  | 0.0000  |
| 29    | 1          | Gemini 4 Neon   | all at once from the step | –      | –      | –       | –       | –       | –       | –       |
| 33    | 1          | Gemini Helium   | after the step            | 0.0037 | 0.0000 | 0.0000  | 0.0000  | 0.0000  | 0.0027  | 0.0000  |
| 33    | 1          | Gemini Helium   | all at once from the step | 0.0000 | 0.0000 | 0.0000  | 0.0000  | 0.0000  | 0.0026  | –       |
| 5     | 1          | DeepSeek flash  | after the step            | 0.0037 | 0.0000 | 0.0064  | 0.0030  | 0.3892  | 0.0000  | 0.0077  |
| 5     | 1          | DeepSeek flash  | all at once from the step | 0.0026 | 0.0000 | 0.0000  | 0.0000  | 0.0077  | 0.0026  | –       |
| 7     | 3          | DeepSeek flash  | after the step            | 0.0074 | 0.0034 | 0.2628  | 0.0000  | 0.0000  | 0.0000  | 0.0026  |
| 7     | 3          | DeepSeek flash  | all at once from the step | 0.0000 | 0.0000 | 0.0077  | 0.0000  | 0.0026  | 0.0000  | –       |
| 17    | 1          | DeepSeek V4 Pro | after the step            | 0.0037 | 0.0000 | 0.0000  | 0.0090  | 0.0227  | 0.0000  | 0.0026  |
| 17    | 1          | DeepSeek V4 Pro | all at once from the step | 0.0128 | 0.0000 | 0.0000  | 0.0000  | 0.0077  | 0.0000  | –       |

**Walking distance**

| Chain | Seed house | Model           | House                     | step 0 | step 5 | step 10 | step 15 | step 20 | step 25 | step 30 |
| ----- | ---------- | --------------- | ------------------------- | ------ | ------ | ------- | ------- | ------- | ------- | ------- |
| 1     | 1          | Sonnet 5.5      | after the step            | 9.56   | 9.78   | 10.15   | 10.35   | 10.48   | 10.82   | 11.11   |
| 1     | 1          | Sonnet 5.5      | all at once from the step | 16.53  | 11.12  | 11.18   | 11.69   | 11.25   | 11.13   | –       |
| 2     | 2          | Sonnet 5.5      | after the step            | 9.91   | 9.87   | 10.23   | 10.28   | 10.48   | 10.83   | 11.42   |
| 2     | 2          | Sonnet 5.5      | all at once from the step | 16.53  | 11.27  | 15.16   | 11.53   | 11.06   | 11.12   | –       |
| 3     | 3          | Sonnet 5.5      | after the step            | 7.96   | 9.75   | 10.07   | 10.56   | 10.70   | 10.74   | 11.02   |
| 3     | 3          | Sonnet 5.5      | all at once from the step | 11.14  | 14.58  | 11.36   | 10.96   | 11.04   | 10.96   | –       |
| 4     | 4          | Sonnet 5.5      | after the step            | 7.60   | 13.19  | 14.04   | 10.59   | 10.63   | 10.89   | 11.27   |
| 4     | 4          | Sonnet 5.5      | all at once from the step | 11.65  | 14.89  | 17.79   | 11.72   | 11.11   | 11.28   | –       |
| 37    | 1          | Sonnet 5.6      | after the step            | 9.56   | 9.73   | –       | –       | –       | –       | –       |
| 37    | 1          | Sonnet 5.6      | all at once from the step | –      | –      | –       | –       | –       | –       | –       |
| 9     | 1          | Opus 5.5        | after the step            | 9.56   | 9.78   | 9.96    | 11.75   | 10.75   | 10.84   | 11.06   |
| 9     | 1          | Opus 5.5        | all at once from the step | 14.77  | 11.19  | 11.10   | 10.29   | 11.14   | 11.19   | –       |
| 41    | 1          | Opus 5.6        | after the step            | 9.56   | 9.75   | 10.13   | 10.39   | 10.43   | 10.60   | 13.80   |
| 41    | 1          | Opus 5.6        | all at once from the step | –      | –      | –       | –       | –       | –       | –       |
| 13    | 1          | Fable 5.2       | after the step            | 9.56   | 9.80   | 10.23   | 10.61   | 10.47   | 13.74   | 11.07   |
| 13    | 1          | Fable 5.2       | all at once from the step | 11.05  | 11.07  | 11.75   | 11.75   | 11.14   | 14.08   | –       |
| 21    | 1          | GPT-6.2 Sol     | after the step            | 9.56   | 9.75   | 12.72   | 10.39   | 10.43   | 13.54   | 10.56   |
| 21    | 1          | GPT-6.2 Sol     | all at once from the step | 11.14  | 11.09  | 10.78   | 11.00   | 10.35   | 11.17   | –       |
| 26    | 1          | GPT-6.3 Astra   | after the step            | 9.56   | 9.02   | 10.23   | 10.60   | 10.56   | 10.67   | 9.93    |
| 26    | 1          | GPT-6.3 Astra   | all at once from the step | 10.16  | 10.34  | 10.26   | 10.29   | 10.37   | 10.24   | –       |
| 29    | 1          | Gemini 4 Neon   | after the step            | 9.56   | 9.03   | 10.23   | 10.60   | 10.56   | 10.86   | 10.29   |
| 29    | 1          | Gemini 4 Neon   | all at once from the step | –      | –      | –       | –       | –       | –       | –       |
| 33    | 1          | Gemini Helium   | after the step            | 9.56   | 9.80   | 13.58   | 10.60   | 10.67   | 10.88   | 11.27   |
| 33    | 1          | Gemini Helium   | all at once from the step | 11.10  | 11.07  | 11.07   | 11.05   | 11.38   | 11.30   | –       |
| 5     | 1          | DeepSeek flash  | after the step            | 9.56   | 15.72  | 11.18   | 15.93   | 16.06   | 18.74   | 14.88   |
| 5     | 1          | DeepSeek flash  | all at once from the step | 15.06  | 16.55  | 18.64   | 18.63   | 17.59   | 17.13   | –       |
| 7     | 3          | DeepSeek flash  | after the step            | 7.96   | 16.57  | 11.68   | 18.77   | 18.78   | 18.77   | 17.59   |
| 7     | 3          | DeepSeek flash  | all at once from the step | 14.18  | 18.31  | 12.91   | 13.04   | 12.90   | 12.05   | –       |
| 17    | 1          | DeepSeek V4 Pro | after the step            | 9.56   | 15.97  | 10.02   | 11.37   | 11.12   | 18.31   | 6.67    |
| 17    | 1          | DeepSeek V4 Pro | all at once from the step | 17.59  | 16.52  | 12.66   | 11.21   | 14.09   | 15.91   | –       |

**Compactness**

| Chain | Seed house | Model           | House                     | step 0 | step 5 | step 10 | step 15 | step 20 | step 25 | step 30 |
| ----- | ---------- | --------------- | ------------------------- | ------ | ------ | ------- | ------- | ------- | ------- | ------- |
| 1     | 1          | Sonnet 5.5      | after the step            | 8      | 2      | 8       | 8       | 12      | 16      | 16      |
| 1     | 1          | Sonnet 5.5      | all at once from the step | 2      | 2      | 8       | 34      | 24      | 14      | –       |
| 2     | 2          | Sonnet 5.5      | after the step            | 12     | 2      | 0       | 6       | 12      | 14      | 0       |
| 2     | 2          | Sonnet 5.5      | all at once from the step | 2      | 4      | 2       | 4       | 8       | 10      | –       |
| 3     | 3          | Sonnet 5.5      | after the step            | 16     | 0      | 6       | 2       | 0       | 2       | 0       |
| 3     | 3          | Sonnet 5.5      | all at once from the step | 0      | 0      | 0       | 10      | 0       | 10      | –       |
| 4     | 4          | Sonnet 5.5      | after the step            | 8      | 2      | 6       | 0       | 6       | 2       | 0       |
| 4     | 4          | Sonnet 5.5      | all at once from the step | 2      | 0      | 24      | 2       | 12      | 4       | –       |
| 37    | 1          | Sonnet 5.6      | after the step            | 8      | 10     | –       | –       | –       | –       | –       |
| 37    | 1          | Sonnet 5.6      | all at once from the step | –      | –      | –       | –       | –       | –       | –       |
| 9     | 1          | Opus 5.5        | after the step            | 8      | 2      | 0       | 0       | 0       | 0       | 0       |
| 9     | 1          | Opus 5.5        | all at once from the step | 0      | 0      | 0       | 0       | 0       | 0       | –       |
| 41    | 1          | Opus 5.6        | after the step            | 8      | 0      | 0       | 6       | 0       | 0       | 0       |
| 41    | 1          | Opus 5.6        | all at once from the step | –      | –      | –       | –       | –       | –       | –       |
| 13    | 1          | Fable 5.2       | after the step            | 8      | 2      | 0       | 2       | 0       | 0       | 2       |
| 13    | 1          | Fable 5.2       | all at once from the step | 0      | 2      | 2       | 2       | 0       | 0       | –       |
| 21    | 1          | GPT-6.2 Sol     | after the step            | 8      | 0      | 6       | 6       | 12      | 14      | 10      |
| 21    | 1          | GPT-6.2 Sol     | all at once from the step | 0      | 0      | 8       | 8       | 2       | 8       | –       |
| 26    | 1          | GPT-6.3 Astra   | after the step            | 8      | 0      | 0       | 0       | 0       | 0       | 0       |
| 26    | 1          | GPT-6.3 Astra   | all at once from the step | 0      | 0      | 0       | 0       | 0       | 0       | –       |
| 29    | 1          | Gemini 4 Neon   | after the step            | 8      | 0      | 0       | 0       | 0       | 0       | 0       |
| 29    | 1          | Gemini 4 Neon   | all at once from the step | –      | –      | –       | –       | –       | –       | –       |
| 33    | 1          | Gemini Helium   | after the step            | 8      | 2      | 0       | 0       | 4       | 4       | 0       |
| 33    | 1          | Gemini Helium   | all at once from the step | 0      | 2      | 0       | 0       | 0       | 2       | –       |
| 5     | 1          | DeepSeek flash  | after the step            | 8      | 0      | 0       | 48      | 0       | 0       | 0       |
| 5     | 1          | DeepSeek flash  | all at once from the step | 28     | 0      | 0       | 0       | 0       | 0       | –       |
| 7     | 3          | DeepSeek flash  | after the step            | 16     | 0      | 0       | 0       | 0       | 0       | 0       |
| 7     | 3          | DeepSeek flash  | all at once from the step | 0      | 0      | 0       | 0       | 0       | 14      | –       |
| 17    | 1          | DeepSeek V4 Pro | after the step            | 8      | 8      | 20      | 60      | 2       | 0       | 0       |
| 17    | 1          | DeepSeek V4 Pro | all at once from the step | 0      | 2      | 0       | 0       | 92      | 0       | –       |

## Appendix D. Run 4, step by step

As in Appendix A.

**Corridor rooms**

| Chain | Seed house | Model          | House                     | step 0 | step 5 | step 10 | step 15 | step 20 | step 25 | step 30 |
| ----- | ---------- | -------------- | ------------------------- | ------ | ------ | ------- | ------- | ------- | ------- | ------- |
| 5     | 1          | Sonnet 5.5     | after the step            | 42     | 46     | 51      | 56      | 58      | 62      | 65      |
| 5     | 1          | Sonnet 5.5     | all at once from the step | 70     | 46     | 52      | 57      | 59      | 65      | –       |
| 6     | 2          | Sonnet 5.5     | after the step            | 42     | 45     | 50      | 53      | 57      | 60      | 64      |
| 6     | 2          | Sonnet 5.5     | all at once from the step | 43     | 68     | 66      | 54      | 58      | 64      | –       |
| 7     | 3          | Sonnet 5.5     | after the step            | 14     | 18     | 23      | 28      | 31      | 33      | 38      |
| 7     | 3          | Sonnet 5.5     | all at once from the step | 12     | 16     | 22      | 29      | 32      | 37      | –       |
| 8     | 4          | Sonnet 5.5     | after the step            | 13     | 18     | 20      | 24      | 27      | 31      | 34      |
| 8     | 4          | Sonnet 5.5     | all at once from the step | 13     | 18     | 20      | 24      | 27      | 33      | –       |
| 37    | 1          | Sonnet 5.6     | after the step            | 42     | 0      | 0       | 0       | 0       | 0       | 0       |
| 37    | 1          | Sonnet 5.6     | all at once from the step | –      | –      | 0       | –       | –       | –       | –       |
| 9     | 1          | Opus 5.5       | after the step            | 42     | 0      | 0       | 0       | 0       | 0       | 0       |
| 9     | 1          | Opus 5.5       | all at once from the step | 0      | 0      | 0       | 0       | 0       | 0       | –       |
| 11    | 3          | Opus 5.5       | after the step            | 14     | 0      | 0       | 0       | 0       | 0       | 0       |
| 11    | 3          | Opus 5.5       | all at once from the step | 0      | 0      | 0       | 0       | 0       | 0       | –       |
| 41    | 1          | Opus 5.6       | after the step            | 42     | 0      | 0       | 0       | 0       | 0       | 0       |
| 41    | 1          | Opus 5.6       | all at once from the step | –      | –      | –       | –       | –       | –       | –       |
| 13    | 1          | Fable 5.2      | after the step            | 42     | 45     | 46      | 47      | 0       | 0       | 0       |
| 13    | 1          | Fable 5.2      | all at once from the step | 0      | 0      | 0       | 47      | 0       | 0       | –       |
| 21    | 1          | GPT-6.2 Sol    | after the step            | 42     | 0      | 0       | 0       | 0       | 0       | 0       |
| 21    | 1          | GPT-6.2 Sol    | all at once from the step | 0      | 0      | 0       | 0       | 0       | 0       | –       |
| 25    | 1          | GPT-6.2 Astra  | after the step            | 42     | 0      | 0       | 0       | 0       | 0       | 0       |
| 25    | 1          | GPT-6.2 Astra  | all at once from the step | 0      | 0      | 0       | 0       | 0       | 0       | –       |
| 26    | 1          | GPT-6.3 Astra  | after the step            | 42     | 0      | 0       | 0       | 0       | 0       | 0       |
| 26    | 1          | GPT-6.3 Astra  | all at once from the step | 0      | 0      | 0       | 0       | 0       | 0       | –       |
| 29    | 1          | Gemini 4 Neon  | after the step            | 42     | 0      | 0       | 0       | 0       | 0       | 0       |
| 29    | 1          | Gemini 4 Neon  | all at once from the step | 0      | 0      | 0       | 0       | 0       | 0       | –       |
| 33    | 1          | Gemini Helium  | after the step            | 42     | 0      | 0       | 0       | 0       | 0       | 0       |
| 33    | 1          | Gemini Helium  | all at once from the step | 0      | 0      | 0       | 0       | 0       | 0       | –       |
| 1     | 1          | DeepSeek flash | after the step            | 42     | 0      | 0       | 0       | 0       | 0       | 0       |
| 1     | 1          | DeepSeek flash | all at once from the step | 0      | 0      | 0       | 0       | 0       | 0       | –       |
| 3     | 3          | DeepSeek flash | after the step            | 14     | 0      | 0       | 0       | 0       | 0       | 0       |
| 3     | 3          | DeepSeek flash | all at once from the step | 0      | 0      | 0       | 0       | 0       | 0       | –       |

**Privacy order**

| Chain | Seed house | Model          | House                     | step 0 | step 5 | step 10 | step 15 | step 20 | step 25 | step 30 |
| ----- | ---------- | -------------- | ------------------------- | ------ | ------ | ------- | ------- | ------- | ------- | ------- |
| 5     | 1          | Sonnet 5.5     | after the step            | 0.0037 | 0.0034 | 0.0032  | 0.0030  | 0.0028  | 0.0027  | 0.0026  |
| 5     | 1          | Sonnet 5.5     | all at once from the step | 0.0026 | 0.0026 | 0.0026  | 0.0026  | 0.0026  | 0.0026  | –       |
| 6     | 2          | Sonnet 5.5     | after the step            | 0.0037 | 0.0034 | 0.0032  | 0.0030  | 0.0028  | 0.0027  | 0.0026  |
| 6     | 2          | Sonnet 5.5     | all at once from the step | 0.0026 | 0.0026 | 0.0026  | 0.0026  | 0.0026  | 0.0026  | –       |
| 7     | 3          | Sonnet 5.5     | after the step            | 0.0074 | 0.0068 | 0.0064  | 0.0060  | 0.0057  | 0.0054  | 0.0051  |
| 7     | 3          | Sonnet 5.5     | all at once from the step | 0.0051 | 0.0051 | 0.0051  | 0.0051  | 0.0051  | 0.0051  | –       |
| 8     | 4          | Sonnet 5.5     | after the step            | 0.0074 | 0.0068 | 0.0064  | 0.0060  | 0.0057  | 0.0054  | 0.0051  |
| 8     | 4          | Sonnet 5.5     | all at once from the step | 0.0051 | 0.0051 | 0.0051  | 0.0051  | 0.0051  | 0.0051  | –       |
| 37    | 1          | Sonnet 5.6     | after the step            | 0.0037 | 0.0000 | 0.0000  | 0.0000  | 0.0000  | 0.0000  | 0.0000  |
| 37    | 1          | Sonnet 5.6     | all at once from the step | –      | –      | 0.0000  | –       | –       | –       | –       |
| 9     | 1          | Opus 5.5       | after the step            | 0.0037 | 0.0000 | 0.0000  | 0.0000  | 0.0000  | 0.0000  | 0.0000  |
| 9     | 1          | Opus 5.5       | all at once from the step | 0.0000 | 0.0000 | 0.0000  | 0.0000  | 0.0000  | 0.0000  | –       |
| 11    | 3          | Opus 5.5       | after the step            | 0.0074 | 0.0034 | 0.0032  | 0.0030  | 0.0028  | 0.0027  | 0.0026  |
| 11    | 3          | Opus 5.5       | all at once from the step | 0.0000 | 0.0026 | 0.0026  | 0.0026  | 0.0026  | 0.0026  | –       |
| 41    | 1          | Opus 5.6       | after the step            | 0.0037 | 0.0000 | 0.0000  | 0.0000  | 0.0028  | 0.0027  | 0.0026  |
| 41    | 1          | Opus 5.6       | all at once from the step | –      | –      | –       | –       | –       | –       | –       |
| 13    | 1          | Fable 5.2      | after the step            | 0.0037 | 0.0034 | 0.0032  | 0.0030  | 0.0028  | 0.0027  | 0.0026  |
| 13    | 1          | Fable 5.2      | all at once from the step | 0.0026 | 0.0026 | 0.0000  | 0.0026  | 0.0026  | 0.0026  | –       |
| 21    | 1          | GPT-6.2 Sol    | after the step            | 0.0037 | 0.0000 | 0.0096  | 0.0030  | 0.0000  | 0.0000  | 0.0077  |
| 21    | 1          | GPT-6.2 Sol    | all at once from the step | 0.0026 | 0.0000 | 0.0077  | 0.0026  | 0.0026  | 0.0000  | –       |
| 25    | 1          | GPT-6.2 Astra  | after the step            | 0.0037 | 0.0034 | 0.0032  | 0.0030  | 0.0028  | 0.0027  | 0.0026  |
| 25    | 1          | GPT-6.2 Astra  | all at once from the step | 0.0026 | 0.0026 | 0.0026  | 0.0026  | 0.0026  | 0.0026  | –       |
| 26    | 1          | GPT-6.3 Astra  | after the step            | 0.0037 | 0.0000 | 0.0000  | 0.0030  | 0.0000  | 0.0000  | 0.0000  |
| 26    | 1          | GPT-6.3 Astra  | all at once from the step | 0.0026 | 0.0000 | 0.0000  | 0.0026  | 0.0000  | 0.0000  | –       |
| 29    | 1          | Gemini 4 Neon  | after the step            | 0.0037 | 0.0034 | 0.0000  | 0.0000  | 0.0000  | 0.0000  | 0.0000  |
| 29    | 1          | Gemini 4 Neon  | all at once from the step | 0.0026 | 0.0026 | 0.0000  | 0.0000  | 0.0000  | 0.0000  | –       |
| 33    | 1          | Gemini Helium  | after the step            | 0.0037 | 0.0034 | 0.0032  | 0.0030  | 0.0000  | 0.0000  | 0.0000  |
| 33    | 1          | Gemini Helium  | all at once from the step | 0.0000 | 0.0026 | 0.0026  | 0.0026  | 0.0000  | 0.0000  | –       |
| 1     | 1          | DeepSeek flash | after the step            | 0.0037 | 0.0103 | 0.0000  | 0.0000  | 0.0028  | 0.0081  | 0.0077  |
| 1     | 1          | DeepSeek flash | all at once from the step | 0.0077 | 0.0077 | 0.0077  | 0.0000  | 0.0026  | 0.0077  | –       |
| 3     | 3          | DeepSeek flash | after the step            | 0.0074 | 0.0034 | 0.0032  | 0.0120  | 0.0085  | 0.0081  | 0.0102  |
| 3     | 3          | DeepSeek flash | all at once from the step | 0.0077 | 0.0026 | 0.0026  | 0.0000  | 0.0077  | 0.0077  | –       |

**Walking distance**

| Chain | Seed house | Model          | House                     | step 0 | step 5 | step 10 | step 15 | step 20 | step 25 | step 30 |
| ----- | ---------- | -------------- | ------------------------- | ------ | ------ | ------- | ------- | ------- | ------- | ------- |
| 5     | 1          | Sonnet 5.5     | after the step            | 9.56   | 9.88   | 10.40   | 10.94   | 11.23   | 11.68   | 12.12   |
| 5     | 1          | Sonnet 5.5     | all at once from the step | 11.70  | 13.88  | 13.79   | 13.38   | 12.60   | 12.01   | –       |
| 6     | 2          | Sonnet 5.5     | after the step            | 9.91   | 10.27  | 10.80   | 11.15   | 11.65   | 12.02   | 12.49   |
| 6     | 2          | Sonnet 5.5     | all at once from the step | 14.58  | 12.15  | 12.40   | 13.77   | 12.95   | 12.40   | –       |
| 7     | 3          | Sonnet 5.5     | after the step            | 7.96   | 8.20   | 8.34    | 8.44    | 8.57    | 8.76    | 8.95    |
| 7     | 3          | Sonnet 5.5     | all at once from the step | 14.93  | 11.77  | 11.63   | 10.81   | 9.81    | 8.86    | –       |
| 8     | 4          | Sonnet 5.5     | after the step            | 7.60   | 7.81   | 8.04    | 8.22    | 8.43    | 8.57    | 8.75    |
| 8     | 4          | Sonnet 5.5     | all at once from the step | 10.53  | 9.95   | 10.24   | 10.53   | 9.28    | 8.74    | –       |
| 37    | 1          | Sonnet 5.6     | after the step            | 9.56   | 9.22   | 13.02   | 13.31   | 13.75   | 13.82   | 10.76   |
| 37    | 1          | Sonnet 5.6     | all at once from the step | –      | –      | 12.63   | –       | –       | –       | –       |
| 9     | 1          | Opus 5.5       | after the step            | 9.56   | 9.80   | 10.22   | 10.61   | 11.57   | 12.78   | 14.20   |
| 9     | 1          | Opus 5.5       | all at once from the step | 13.76  | 11.08  | 13.21   | 11.08   | 14.36   | 11.59   | –       |
| 11    | 3          | Opus 5.5       | after the step            | 7.96   | 12.44  | 13.12   | 13.83   | 14.52   | 14.79   | 15.41   |
| 11    | 3          | Opus 5.5       | all at once from the step | 11.09  | 16.29  | 16.21   | 16.01   | 15.22   | 15.43   | –       |
| 41    | 1          | Opus 5.6       | after the step            | 9.56   | 9.79   | 10.22   | 10.61   | 10.71   | 10.84   | 11.06   |
| 41    | 1          | Opus 5.6       | all at once from the step | –      | –      | –       | –       | –       | –       | –       |
| 13    | 1          | Fable 5.2      | after the step            | 9.56   | 9.98   | 9.72    | 10.16   | 12.32   | 12.91   | 13.05   |
| 13    | 1          | Fable 5.2      | all at once from the step | 13.89  | 13.16  | 11.50   | 11.82   | 12.76   | 13.55   | –       |
| 21    | 1          | GPT-6.2 Sol    | after the step            | 9.56   | 12.34  | 12.64   | 10.55   | 13.74   | 11.14   | 11.54   |
| 21    | 1          | GPT-6.2 Sol    | all at once from the step | 13.60  | 10.92  | 11.25   | 13.74   | 10.62   | 11.38   | –       |
| 25    | 1          | GPT-6.2 Astra  | after the step            | 9.56   | 11.97  | 9.95    | 11.61   | 12.16   | 13.60   | 13.54   |
| 25    | 1          | GPT-6.2 Astra  | all at once from the step | 12.25  | 13.66  | 12.61   | 12.81   | 11.67   | 13.77   | –       |
| 26    | 1          | GPT-6.3 Astra  | after the step            | 9.56   | 9.91   | 9.81    | 10.93   | 11.01   | 11.31   | 11.71   |
| 26    | 1          | GPT-6.3 Astra  | all at once from the step | 10.39  | 12.09  | 10.86   | 11.92   | 11.84   | 11.51   | –       |
| 29    | 1          | Gemini 4 Neon  | after the step            | 9.56   | 9.16   | 10.19   | 10.38   | 10.89   | 12.63   | 13.01   |
| 29    | 1          | Gemini 4 Neon  | all at once from the step | 10.23  | 10.81  | 10.92   | 11.23   | 11.40   | 13.01   | –       |
| 33    | 1          | Gemini Helium  | after the step            | 9.56   | 9.34   | 10.19   | 10.51   | 10.66   | 11.48   | 11.11   |
| 33    | 1          | Gemini Helium  | all at once from the step | 11.06  | 11.88  | 11.00   | 10.98   | 11.70   | 11.68   | –       |
| 1     | 1          | DeepSeek flash | after the step            | 9.56   | 13.11  | 14.37   | 10.73   | 14.33   | 17.66   | 17.02   |
| 1     | 1          | DeepSeek flash | all at once from the step | 11.73  | 17.01  | 12.42   | 12.01   | 15.28   | 15.04   | –       |
| 3     | 3          | DeepSeek flash | after the step            | 7.96   | 16.02  | 15.50   | 15.78   | 10.81   | 16.85   | 12.87   |
| 3     | 3          | DeepSeek flash | all at once from the step | 12.20  | 20.19  | 18.80   | 17.59   | 14.85   | 18.06   | –       |

**Compactness**

| Chain | Seed house | Model          | House                     | step 0 | step 5 | step 10 | step 15 | step 20 | step 25 | step 30 |
| ----- | ---------- | -------------- | ------------------------- | ------ | ------ | ------- | ------- | ------- | ------- | ------- |
| 5     | 1          | Sonnet 5.5     | after the step            | 8      | 8      | 12      | 16      | 12      | 12      | 12      |
| 5     | 1          | Sonnet 5.5     | all at once from the step | 2      | 20     | 26      | 22      | 18      | 16      | –       |
| 6     | 2          | Sonnet 5.5     | after the step            | 12     | 10     | 14      | 16      | 18      | 18      | 18      |
| 6     | 2          | Sonnet 5.5     | all at once from the step | 30     | 10     | 18      | 24      | 22      | 18      | –       |
| 7     | 3          | Sonnet 5.5     | after the step            | 16     | 12     | 14      | 10      | 8       | 8       | 8       |
| 7     | 3          | Sonnet 5.5     | all at once from the step | 12     | 18     | 24      | 10      | 14      | 6       | –       |
| 8     | 4          | Sonnet 5.5     | after the step            | 8      | 4      | 4       | 6       | 8       | 6       | 6       |
| 8     | 4          | Sonnet 5.5     | all at once from the step | 30     | 6      | 24      | 22      | 14      | 4       | –       |
| 37    | 1          | Sonnet 5.6     | after the step            | 8      | 6      | 0       | 6       | 2       | 2       | 2       |
| 37    | 1          | Sonnet 5.6     | all at once from the step | –      | –      | 0       | –       | –       | –       | –       |
| 9     | 1          | Opus 5.5       | after the step            | 8      | 2      | 0       | 2       | 4       | 4       | 0       |
| 9     | 1          | Opus 5.5       | all at once from the step | 0      | 2      | 2       | 6       | 0       | 8       | –       |
| 11    | 3          | Opus 5.5       | after the step            | 16     | 4      | 4       | 6       | 10      | 8       | 8       |
| 11    | 3          | Opus 5.5       | all at once from the step | 0      | 8      | 2       | 4       | 18      | 4       | –       |
| 41    | 1          | Opus 5.6       | after the step            | 8      | 2      | 0       | 2       | 4       | 8       | 4       |
| 41    | 1          | Opus 5.6       | all at once from the step | –      | –      | –       | –       | –       | –       | –       |
| 13    | 1          | Fable 5.2      | after the step            | 8      | 10     | 12      | 14      | 14      | 12      | 8       |
| 13    | 1          | Fable 5.2      | all at once from the step | 0      | 0      | 6       | 26      | 12      | 16      | –       |
| 21    | 1          | GPT-6.2 Sol    | after the step            | 8      | 10     | 12      | 8       | 4       | 18      | 30      |
| 21    | 1          | GPT-6.2 Sol    | all at once from the step | 6      | 12     | 18      | 6       | 4       | 14      | –       |
| 25    | 1          | GPT-6.2 Astra  | after the step            | 8      | 6      | 2       | 8       | 10      | 12      | 14      |
| 25    | 1          | GPT-6.2 Astra  | all at once from the step | 4      | 8      | 0       | 4       | 8       | 12      | –       |
| 26    | 1          | GPT-6.3 Astra  | after the step            | 8      | 8      | 6       | 0       | 2       | 2       | 4       |
| 26    | 1          | GPT-6.3 Astra  | all at once from the step | 0      | 4      | 0       | 0       | 2       | 4       | –       |
| 29    | 1          | Gemini 4 Neon  | after the step            | 8      | 0      | 2       | 0       | 0       | 0       | 0       |
| 29    | 1          | Gemini 4 Neon  | all at once from the step | 0      | 0      | 0       | 0       | 0       | 0       | –       |
| 33    | 1          | Gemini Helium  | after the step            | 8      | 6      | 2       | 6       | 4       | 4       | 2       |
| 33    | 1          | Gemini Helium  | all at once from the step | 2      | 6      | 6       | 8       | 10      | 2       | –       |
| 1     | 1          | DeepSeek flash | after the step            | 8      | 2      | 28      | 0       | 0       | 2       | 58      |
| 1     | 1          | DeepSeek flash | all at once from the step | 0      | 8      | 0       | 0       | 6       | 2       | –       |
| 3     | 3          | DeepSeek flash | after the step            | 16     | 2      | 6       | 0       | 0       | 14      | 12      |
| 3     | 3          | DeepSeek flash | all at once from the step | 0      | 62     | 2       | 0       | 0       | 0       | –       |

## Appendix E. Run 5, step by step

As in Appendix A.

**Corridor rooms**

| Chain | Seed house | Model          | House                     | step 0 | step 5 | step 10 | step 15 | step 20 | step 25 | step 30 |
| ----- | ---------- | -------------- | ------------------------- | ------ | ------ | ------- | ------- | ------- | ------- | ------- |
| 5     | 1          | Sonnet 5.5     | after the step            | 42     | 45     | 49      | 54      | 58      | 63      | 67      |
| 5     | 1          | Sonnet 5.5     | all at once from the step | 67     | 64     | 64      | 66      | 66      | 67      | –       |
| 7     | 3          | Sonnet 5.5     | after the step            | 14     | 18     | 23      | 28      | 31      | 35      | 38      |
| 7     | 3          | Sonnet 5.5     | all at once from the step | 40     | 27     | 41      | 41      | 39      | 40      | –       |
| 37    | 1          | Sonnet 5.6     | after the step            | 42     | 42     | 43      | 43      | 43      | 43      | 44      |
| 37    | 1          | Sonnet 5.6     | all at once from the step | –      | 0      | 43      | –       | –       | –       | –       |
| 9     | 1          | Opus 5.5       | after the step            | 42     | 46     | 50      | 55      | 59      | 61      | 65      |
| 9     | 1          | Opus 5.5       | all at once from the step | 41     | 45     | 65      | 53      | 64      | 64      | –       |
| 41    | 1          | Opus 5.6       | after the step            | 42     | 44     | 44      | 44      | 44      | 44      | 45      |
| 41    | 1          | Opus 5.6       | all at once from the step | 46     | 44     | 46      | 44      | 44      | 44      | –       |
| 13    | 1          | Fable 5.2      | after the step            | 42     | 46     | 49      | 53      | 57      | 60      | 63      |
| 13    | 1          | Fable 5.2      | all at once from the step | 58     | 66     | 63      | 65      | 64      | 63      | –       |
| 21    | 1          | GPT-6.2 Sol    | after the step            | 42     | 0      | 0       | 0       | 0       | 0       | 0       |
| 21    | 1          | GPT-6.2 Sol    | all at once from the step | 0      | 0      | 0       | 0       | 0       | 0       | –       |
| 22    | 2          | GPT-6.2 Sol    | after the step            | 42     | 0      | 0       | 0       | 0       | 0       | 1       |
| 22    | 2          | GPT-6.2 Sol    | all at once from the step | 0      | 0      | 0       | 0       | 0       | 0       | –       |
| 23    | 3          | GPT-6.2 Sol    | after the step            | 14     | 0      | 0       | 0       | 0       | 0       | 0       |
| 23    | 3          | GPT-6.2 Sol    | all at once from the step | 0      | 0      | 0       | 0       | 0       | 0       | –       |
| 25    | 1          | GPT-6.2 Astra  | after the step            | 42     | 46     | 48      | 59      | 61      | 61      | 61      |
| 25    | 1          | GPT-6.2 Astra  | all at once from the step | 55     | 51     | 53      | 64      | 65      | 61      | –       |
| 26    | 1          | GPT-6.3 Astra  | after the step            | 42     | 50     | 55      | 60      | 64      | 68      | 72      |
| 26    | 1          | GPT-6.3 Astra  | all at once from the step | 0      | 60     | 58      | 70      | 74      | 78      | –       |
| 29    | 1          | Gemini 4 Neon  | after the step            | 42     | 46     | 50      | 54      | 58      | 59      | 62      |
| 29    | 1          | Gemini 4 Neon  | all at once from the step | 44     | 50     | 52      | 63      | 64      | 62      | –       |
| 33    | 1          | Gemini Helium  | after the step            | 42     | 46     | 49      | 53      | 56      | 59      | 62      |
| 33    | 1          | Gemini Helium  | all at once from the step | 70     | 71     | 69      | 63      | 65      | 63      | –       |
| 1     | 1          | DeepSeek flash | after the step            | 42     | 44     | 47      | 50      | 49      | 49      | 51      |
| 1     | 1          | DeepSeek flash | all at once from the step | 63     | 69     | 47      | 65      | 57      | 49      | –       |
| 3     | 3          | DeepSeek flash | after the step            | 14     | 15     | 17      | 28      | 31      | 38      | 40      |
| 3     | 3          | DeepSeek flash | all at once from the step | 14     | 15     | 17      | 28      | 31      | 38      | –       |

**Privacy order**

| Chain | Seed house | Model          | House                     | step 0 | step 5 | step 10 | step 15 | step 20 | step 25 | step 30 |
| ----- | ---------- | -------------- | ------------------------- | ------ | ------ | ------- | ------- | ------- | ------- | ------- |
| 5     | 1          | Sonnet 5.5     | after the step            | 0.0037 | 0.0034 | 0.0032  | 0.0030  | 0.0028  | 0.0027  | 0.0026  |
| 5     | 1          | Sonnet 5.5     | all at once from the step | 0.0026 | 0.0026 | 0.0026  | 0.0026  | 0.0026  | 0.0026  | –       |
| 7     | 3          | Sonnet 5.5     | after the step            | 0.0074 | 0.0068 | 0.0064  | 0.0060  | 0.0057  | 0.0054  | 0.0051  |
| 7     | 3          | Sonnet 5.5     | all at once from the step | 0.0051 | 0.0051 | 0.0051  | 0.0051  | 0.0051  | 0.0051  | –       |
| 37    | 1          | Sonnet 5.6     | after the step            | 0.0037 | 0.0034 | 0.0032  | 0.0030  | 0.0028  | 0.0027  | 0.0026  |
| 37    | 1          | Sonnet 5.6     | all at once from the step | –      | 0.0000 | 0.0026  | –       | –       | –       | –       |
| 9     | 1          | Opus 5.5       | after the step            | 0.0037 | 0.0034 | 0.0032  | 0.0030  | 0.0028  | 0.0027  | 0.0026  |
| 9     | 1          | Opus 5.5       | all at once from the step | 0.0026 | 0.0026 | 0.0026  | 0.0026  | 0.0026  | 0.0026  | –       |
| 41    | 1          | Opus 5.6       | after the step            | 0.0037 | 0.0034 | 0.0032  | 0.0030  | 0.0028  | 0.0027  | 0.0026  |
| 41    | 1          | Opus 5.6       | all at once from the step | 0.0000 | 0.0026 | 0.0026  | 0.0026  | 0.0026  | 0.0026  | –       |
| 13    | 1          | Fable 5.2      | after the step            | 0.0037 | 0.0034 | 0.0032  | 0.0030  | 0.0028  | 0.0027  | 0.0026  |
| 13    | 1          | Fable 5.2      | all at once from the step | 0.0026 | 0.0026 | 0.0026  | 0.0026  | 0.0026  | 0.0026  | –       |
| 21    | 1          | GPT-6.2 Sol    | after the step            | 0.0037 | 0.0034 | 0.0032  | 0.0030  | 0.0028  | 0.0027  | 0.0026  |
| 21    | 1          | GPT-6.2 Sol    | all at once from the step | 0.0026 | 0.0026 | 0.0026  | 0.0026  | 0.0026  | 0.0026  | –       |
| 22    | 2          | GPT-6.2 Sol    | after the step            | 0.0037 | 0.0000 | 0.0000  | 0.0000  | 0.0000  | 0.0000  | 0.0000  |
| 22    | 2          | GPT-6.2 Sol    | all at once from the step | 0.0000 | 0.0000 | 0.0000  | 0.0000  | 0.0000  | 0.0000  | –       |
| 23    | 3          | GPT-6.2 Sol    | after the step            | 0.0074 | 0.0034 | 0.0032  | 0.0030  | 0.0028  | 0.0027  | 0.0026  |
| 23    | 3          | GPT-6.2 Sol    | all at once from the step | 0.0026 | 0.0026 | 0.0026  | 0.0026  | 0.0026  | 0.0026  | –       |
| 25    | 1          | GPT-6.2 Astra  | after the step            | 0.0037 | 0.0034 | 0.0032  | 0.0030  | 0.0028  | 0.0027  | 0.0026  |
| 25    | 1          | GPT-6.2 Astra  | all at once from the step | 0.0026 | 0.0026 | 0.0026  | 0.0026  | 0.0026  | 0.0026  | –       |
| 26    | 1          | GPT-6.3 Astra  | after the step            | 0.0037 | 0.0034 | 0.0032  | 0.0030  | 0.0028  | 0.0027  | 0.0026  |
| 26    | 1          | GPT-6.3 Astra  | all at once from the step | 0.0026 | 0.0026 | 0.0026  | 0.0026  | 0.0026  | 0.0026  | –       |
| 29    | 1          | Gemini 4 Neon  | after the step            | 0.0037 | 0.0034 | 0.0032  | 0.0030  | 0.0028  | 0.0027  | 0.0026  |
| 29    | 1          | Gemini 4 Neon  | all at once from the step | 0.0026 | 0.0026 | 0.0026  | 0.0026  | 0.0026  | 0.0026  | –       |
| 33    | 1          | Gemini Helium  | after the step            | 0.0037 | 0.0034 | 0.0032  | 0.0030  | 0.0028  | 0.0027  | 0.0026  |
| 33    | 1          | Gemini Helium  | all at once from the step | 0.0026 | 0.0026 | 0.0026  | 0.0026  | 0.0026  | 0.0026  | –       |
| 1     | 1          | DeepSeek flash | after the step            | 0.0037 | 0.0034 | 0.0032  | 0.0030  | 0.0028  | 0.0027  | 0.0026  |
| 1     | 1          | DeepSeek flash | all at once from the step | 0.0026 | 0.0026 | 0.0026  | 0.0026  | 0.0026  | 0.0026  | –       |
| 3     | 3          | DeepSeek flash | after the step            | 0.0074 | 0.0068 | 0.0064  | 0.0060  | 0.0057  | 0.0054  | 0.0051  |
| 3     | 3          | DeepSeek flash | all at once from the step | 0.0051 | 0.0051 | 0.0051  | 0.0051  | 0.0051  | 0.0051  | –       |

**Walking distance**

| Chain | Seed house | Model          | House                     | step 0 | step 5 | step 10 | step 15 | step 20 | step 25 | step 30 |
| ----- | ---------- | -------------- | ------------------------- | ------ | ------ | ------- | ------- | ------- | ------- | ------- |
| 5     | 1          | Sonnet 5.5     | after the step            | 9.56   | 9.95   | 10.39   | 10.70   | 10.92   | 11.25   | 11.58   |
| 5     | 1          | Sonnet 5.5     | all at once from the step | 11.46  | 11.78  | 12.18   | 11.78   | 11.33   | 11.76   | –       |
| 7     | 3          | Sonnet 5.5     | after the step            | 7.96   | 8.09   | 8.24    | 8.44    | 8.61    | 8.76    | 8.92    |
| 7     | 3          | Sonnet 5.5     | all at once from the step | 8.95   | 10.15  | 8.80    | 8.86    | 8.91    | 8.87    | –       |
| 37    | 1          | Sonnet 5.6     | after the step            | 9.56   | 10.62  | 11.48   | 12.43   | 13.23   | 13.80   | 14.37   |
| 37    | 1          | Sonnet 5.6     | all at once from the step | –      | 14.58  | 14.68   | –       | –       | –       | –       |
| 9     | 1          | Opus 5.5       | after the step            | 9.56   | 9.93   | 10.29   | 10.85   | 11.26   | 11.59   | 11.93   |
| 9     | 1          | Opus 5.5       | all at once from the step | 13.39  | 14.30  | 11.59   | 12.86   | 12.00   | 12.06   | –       |
| 41    | 1          | Opus 5.6       | after the step            | 9.56   | 9.99   | 10.83   | 11.85   | 12.71   | 13.68   | 14.40   |
| 41    | 1          | Opus 5.6       | all at once from the step | 10.43  | 14.35  | 11.40   | 14.31   | 14.54   | 14.29   | –       |
| 13    | 1          | Fable 5.2      | after the step            | 9.56   | 10.01  | 10.47   | 10.78   | 11.07   | 11.49   | 11.80   |
| 13    | 1          | Fable 5.2      | all at once from the step | 11.95  | 11.81  | 11.85   | 11.79   | 11.87   | 11.69   | –       |
| 21    | 1          | GPT-6.2 Sol    | after the step            | 9.56   | 9.91   | 10.42   | 10.93   | 11.29   | 11.89   | 12.85   |
| 21    | 1          | GPT-6.2 Sol    | all at once from the step | 10.88  | 10.58  | 11.33   | 12.17   | 11.90   | 12.85   | –       |
| 22    | 2          | GPT-6.2 Sol    | after the step            | 9.91   | 10.75  | 11.00   | 11.26   | 11.73   | 12.23   | 12.67   |
| 22    | 2          | GPT-6.2 Sol    | all at once from the step | 11.11  | 12.48  | 11.54   | 12.69   | 12.49   | 12.72   | –       |
| 23    | 3          | GPT-6.2 Sol    | after the step            | 7.96   | 11.35  | 11.92   | 12.34   | 12.93   | 13.57   | 15.89   |
| 23    | 3          | GPT-6.2 Sol    | all at once from the step | 12.65  | 13.13  | 13.85   | 12.52   | 14.04   | 11.89   | –       |
| 25    | 1          | GPT-6.2 Astra  | after the step            | 9.56   | 10.07  | 10.64   | 8.78    | 9.19    | 9.81    | 10.44   |
| 25    | 1          | GPT-6.2 Astra  | all at once from the step | 10.66  | 13.48  | 11.95   | 9.00    | 10.08   | 10.44   | –       |
| 26    | 1          | GPT-6.3 Astra  | after the step            | 9.56   | 7.60   | 7.74    | 7.73    | 7.75    | 7.81    | 7.91    |
| 26    | 1          | GPT-6.3 Astra  | all at once from the step | 11.05  | 8.08   | 8.86    | 7.95    | 7.71    | 7.75    | –       |
| 29    | 1          | Gemini 4 Neon  | after the step            | 9.56   | 9.78   | 10.15   | 10.41   | 10.82   | 10.94   | 11.22   |
| 29    | 1          | Gemini 4 Neon  | all at once from the step | 12.99  | 13.38  | 11.18   | 10.28   | 11.73   | 11.41   | –       |
| 33    | 1          | Gemini Helium  | after the step            | 9.56   | 10.00  | 10.29   | 10.74   | 11.18   | 11.62   | 11.96   |
| 33    | 1          | Gemini Helium  | all at once from the step | 12.16  | 12.13  | 12.15   | 11.72   | 12.11   | 12.09   | –       |
| 1     | 1          | DeepSeek flash | after the step            | 9.56   | 10.23  | 11.05   | 11.51   | 11.97   | 12.49   | 12.92   |
| 1     | 1          | DeepSeek flash | all at once from the step | 13.32  | 12.36  | 13.77   | 14.13   | 12.72   | 12.89   | –       |
| 3     | 3          | DeepSeek flash | after the step            | 7.96   | 8.32   | 8.67    | 10.65   | 11.06   | 11.20   | 11.53   |
| 3     | 3          | DeepSeek flash | all at once from the step | 12.84  | 12.51  | 12.02   | 12.93   | 12.55   | 11.80   | –       |

**Compactness**

| Chain | Seed house | Model          | House                     | step 0 | step 5 | step 10 | step 15 | step 20 | step 25 | step 30 |
| ----- | ---------- | -------------- | ------------------------- | ------ | ------ | ------- | ------- | ------- | ------- | ------- |
| 5     | 1          | Sonnet 5.5     | after the step            | 8      | 12     | 10      | 10      | 10      | 12      | 10      |
| 5     | 1          | Sonnet 5.5     | all at once from the step | 6      | 10     | 12      | 10      | 10      | 12      | –       |
| 7     | 3          | Sonnet 5.5     | after the step            | 16     | 10     | 12      | 16      | 8       | 4       | 2       |
| 7     | 3          | Sonnet 5.5     | all at once from the step | 18     | 16     | 8       | 16      | 4       | 2       | –       |
| 37    | 1          | Sonnet 5.6     | after the step            | 8      | 10     | 12      | 14      | 18      | 20      | 24      |
| 37    | 1          | Sonnet 5.6     | all at once from the step | –      | 0      | 18      | –       | –       | –       | –       |
| 9     | 1          | Opus 5.5       | after the step            | 8      | 10     | 8       | 10      | 6       | 6       | 6       |
| 9     | 1          | Opus 5.5       | all at once from the step | 34     | 10     | 10      | 20      | 4       | 4       | –       |
| 41    | 1          | Opus 5.6       | after the step            | 8      | 12     | 12      | 14      | 18      | 20      | 22      |
| 41    | 1          | Opus 5.6       | all at once from the step | 4      | 18     | 20      | 22      | 28      | 20      | –       |
| 13    | 1          | Fable 5.2      | after the step            | 8      | 8      | 8       | 8       | 6       | 8       | 6       |
| 13    | 1          | Fable 5.2      | all at once from the step | 10     | 6      | 6       | 8       | 6       | 8       | –       |
| 21    | 1          | GPT-6.2 Sol    | after the step            | 8      | 8      | 6       | 4       | 4       | 2       | 0       |
| 21    | 1          | GPT-6.2 Sol    | all at once from the step | 6      | 0      | 6       | 6       | 2       | 0       | –       |
| 22    | 2          | GPT-6.2 Sol    | after the step            | 12     | 6      | 10      | 14      | 12      | 14      | 12      |
| 22    | 2          | GPT-6.2 Sol    | all at once from the step | 2      | 8      | 0       | 10      | 12      | 14      | –       |
| 23    | 3          | GPT-6.2 Sol    | after the step            | 16     | 10     | 10      | 8       | 10      | 10      | 10      |
| 23    | 3          | GPT-6.2 Sol    | all at once from the step | 4      | 4      | 12      | 10      | 12      | 12      | –       |
| 25    | 1          | GPT-6.2 Astra  | after the step            | 8      | 8      | 8       | 6       | 6       | 4       | 8       |
| 25    | 1          | GPT-6.2 Astra  | all at once from the step | 0      | 4      | 4       | 2       | 2       | 8       | –       |
| 26    | 1          | GPT-6.3 Astra  | after the step            | 8      | 8      | 6       | 6       | 4       | 4       | 2       |
| 26    | 1          | GPT-6.3 Astra  | all at once from the step | 0      | 0      | 2       | 2       | 2       | 2       | –       |
| 29    | 1          | Gemini 4 Neon  | after the step            | 8      | 8      | 6       | 6       | 4       | 6       | 4       |
| 29    | 1          | Gemini 4 Neon  | all at once from the step | 8      | 0      | 2       | 0       | 2       | 4       | –       |
| 33    | 1          | Gemini Helium  | after the step            | 8      | 8      | 6       | 6       | 4       | 4       | 4       |
| 33    | 1          | Gemini Helium  | all at once from the step | 2      | 2      | 2       | 6       | 2       | 2       | –       |
| 1     | 1          | DeepSeek flash | after the step            | 8      | 10     | 14      | 14      | 14      | 16      | 14      |
| 1     | 1          | DeepSeek flash | all at once from the step | 24     | 10     | 30      | 34      | 12      | 22      | –       |
| 3     | 3          | DeepSeek flash | after the step            | 16     | 12     | 18      | 16      | 14      | 16      | 10      |
| 3     | 3          | DeepSeek flash | all at once from the step | 40     | 32     | 32      | 16      | 14      | 16      | –       |

## Appendix F. Incremental token usage across runs

The table shows **input / output tokens, in thousands**, for each completed House 1
incremental chain. Totals include all attempts at the 30 incremental steps, including
retries. A range gives the lowest and highest totals across repeated chains at the
same effort. A dash means no completed chain for that model and effort in the comparison.

| Model           | Effort | Run 1                   | Run 2                   | Run 3         | Run 4                    | Run 5        |
| --------------- | ------ | ----------------------- | ----------------------- | ------------- | ------------------------ | ------------ |
| GPT-6.3 Astra   | Medium | 107.2 / 13.3            | –                       | 109.3 / 21.5  | 103.2 / 14.9             | 80.8 / 3.7   |
| GPT-6.2 Astra   | Medium | 95.3 / 8.2              | –                       | –             | 97.8 / 28.3              | 81.2 / 7.8   |
| GPT-6.2 Sol     | Medium | 104.6 / 33.1            | –                       | 106.3 / 121.2 | 94.8 / 119.7             | 96.4 / 17.2  |
| GPT-6 Luna      | Medium | –                       | 178.8 / 91.0            | –             | –                        | –            |
| Sonnet 5.5      | Medium | 126.0 / 29.7            | 112.2–112.3 / 18.4–18.6 | 134.5 / 50.1  | 115.5 / 18.9             | 114.0 / 18.3 |
| Sonnet 5.6      | Medium | 132.6 / 49.3            | –                       | –             | 141.4 / 135.7            | 110.3 / 34.1 |
| Opus 5.5        | Medium | 139.8 / 38.0            | –                       | 149.3 / 207.1 | 137.3–147.7 / 99.2–125.7 | 113.8 / 36.2 |
| Opus 5.5        | High   | –                       | –                       | –             | 138.1 / 525.2            | –            |
| Opus 5.6        | Medium | 124.9 / 28.5            | –                       | 125.8 / 176.2 | 121.5 / 91.3             | 101.9 / 28.9 |
| Fable 5.2       | Medium | 125.2–130.1 / 32.9–37.8 | –                       | 137.7 / 78.2  | 142.1 / 66.1             | 113.8 / 28.1 |
| Gemini 4 Neon   | Medium | 121.2 / 429.3           | –                       | 125.5 / 793.7 | 127.1 / 530.6            | 96.7 / 221.7 |
| Gemini Helium   | Medium | 95.4 / 85.1             | –                       | 128.1 / 355.8 | 126.7 / 212.2            | 97.0 / 98.3  |
| DeepSeek flash  | Low    | 89.9 / 164.3            | –                       | 120.8 / 642.5 | 105.5 / 578.5            | 83.6 / 219.7 |
| DeepSeek V4 Pro | Low    | –                       | –                       | 136.8 / 664.9 | –                        | –            |

Input includes cache reads and writes where reported. For Codex, the reported input
total already includes cached tokens. For Claude Code, the table sums input, cache
writes and cache reads. The DeepSeek adapter already adds cache writes to its input
count, and the Antigravity CLI reports cache reads separately without cache writes, so the table adds cache reads for
both. GPT-6 Luna uses the input and output totals from
the last complete Copilot accounting snapshot in each attempt's raw usage events.
Output uses each harness's reported total. Thinking tokens are already part of output
where the harness reports them separately.

These totals reflect the prompt and instructions sent by each harness, as well as differences
between models and effort settings. The per-run cost tables give the available dollar figures.

## Appendix G. Incremental call times across runs

The table shows the total recorded wall-clock time for the incremental calls on House 1.
For each completed chain, the total sums the runner's per-call durations for all attempts
at the 30 incremental steps, including retries. It excludes all-at-once calls and time
between calls. Times are shown as minutes and seconds, with hours where needed.

| Model           | Effort | Run 1     | Run 2 | Run 3   | Run 4       | Run 5 |
| --------------- | ------ | --------- | ----- | ------- | ----------- | ----- |
| GPT-6.3 Astra   | Medium | 9:07      | –     | 14:22   | 12:38       | 5:23  |
| GPT-6.2 Astra   | Medium | 6:52      | –     | –       | 23:17       | 8:04  |
| GPT-6.2 Sol     | Medium | 13:10     | –     | 42:36   | 42:01       | 7:39  |
| GPT-6 Luna      | Medium | –         | –     | –       | –           | –     |
| Sonnet 5.5      | Medium | –         | 3:44  | 8:05    | 4:36        | 4:09  |
| Sonnet 5.6      | Medium | 6:41      | –     | –       | 17:07       | 4:40  |
| Opus 5.5        | Medium | 7:05      | –     | 35:12   | 16:53–19:58 | 6:40  |
| Opus 5.5        | High   | –         | –     | –       | 1:23:24     | –     |
| Opus 5.6        | Medium | 5:02      | –     | 28:59   | 15:35       | 5:11  |
| Fable 5.2       | Medium | 6:21–7:20 | –     | 14:44   | 12:21       | 6:50  |
| Gemini 4 Neon   | Medium | 48:59     | –     | 1:27:58 | 59:56       | 25:16 |
| Gemini Helium   | Medium | 6:18      | –     | 22:02   | 13:08       | 6:53  |
| DeepSeek flash  | Low    | 16:00     | –     | 59:21   | 1:03:34     | 25:00 |
| DeepSeek V4 Pro | Low    | –         | –     | 1:55:11 | –           | –     |

A range gives the shortest and longest observed totals across repeated chains for the
same house, model, effort and run condition. Both endpoints are measured chain totals.

- Fable 5.2 in Run 1 took 6:21 in chain 13 (32 attempts) and 7:20 in chain 17 (33 attempts).
- Opus 5.5 at medium effort in Run 4 took 16:53 in chain 9 (30 attempts) and 19:58 in
  chain 17 (32 attempts).

A dash means there is no completed chain with runner timings for every incremental attempt.
Run 1 Sonnet chain 1, Run 2 Sonnet chain 1, and Run 2 GPT-6 Luna chain 5 lack those
measurements. The Run 2 Sonnet figure comes from chain 9. The table uses the same timing
field throughout, and the totals include the time spent in the corresponding harness.

## Reproducibility

The data are in `runs_100_rooms/` (run 1), `runs_100_rooms_no_hallways/` (run 2), `runs_100_rooms_refactor/` (run 3),
`runs_100_rooms_refactor_cost/` (run 4) and `runs_100_rooms_cost/` (run 5). Every agent's work is one JSON record with
its script, the house it produced, the house's scores and the agent's token usage, where the harness reports it. The seed houses and the code that
made them are in `runs_100_rooms/seeds/`. The chains were run with `python -m house.run_100_rooms` as described in
[running the experiment](docs/running-the-experiment.md#70-to-100-room-chains); the DeepSeek chains used the separate
adapter, flash in runs 1, 3, 4 and 5 and V4 Pro (model `deepseek-v4-pro`) in run 3. This report is generated by
`python paper/build_report_100_rooms.py` from
`paper/REPORT_100_rooms.template.md`.
