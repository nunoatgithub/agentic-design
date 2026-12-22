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
    {{r1_versions}}); eight in run 2, two per seed house ({{r2_s_versions}}); four in run 3 ({{r3_s_versions}}); four
    in run 4 ({{r4_s_versions}}); and two in run 5, houses 1 and 3 ({{r5_s_versions}}).
  - Claude Opus 5.5 at medium effort, through Claude Code: two chains in run 1, houses 1 and 2; one in each of
    runs 3 and 5, house 1; and two in run 4, houses 1 and 3 ({{o_versions}}).
  - Claude Fable 5.2 at medium effort, through Claude Code ({{f_versions}}): three chains in run 1, two on house 1 and
    one on house 2, and one in each of runs 3, 4 and 5, house 1.
  - DeepSeek flash (DeepSeek-V4.1-Flash-1017) at low thinking, through a separate adapter (version
    {{r3_adapter_version}}): two chains, houses 1 and 3, in each of runs 1, 3, 4 and 5.
  - DeepSeek V4 Pro (DeepSeek-V4-Pro-0813) at low thinking, through the same adapter (version
    {{r3_adapter_version}}): one chain, house 1, in run 3.
  - GPT-6 Luna at medium effort: four chains in run 2, one per seed house ({{r2_l_version}}).
  - GPT-6.2 Sol at medium effort, through Codex ({{codex_version}}): two chains in run 1, houses 1 and 2; one in each of
    runs 3 and 4, house 1; and three in run 5, houses 1, 2 and 3.
  - GPT-6.2 Astra at medium effort, through Codex ({{codex_version}}): one chain, house 1, in each of runs 1, 4 and 5.
  - GPT-6.3 Astra at medium effort, through Codex ({{codex63_version}}): one chain, house 1, in each of runs 1, 3, 4
    and 5.
  - Claude Sonnet 5.6 at medium effort, through Claude Code ({{claude56_version}}): one chain, house 1, in each of
    runs 1, 3 (stopped at step 6 after repeated code-block rejections), 4 and 5.
  - Claude Opus 5.6 at medium effort, through Claude Code ({{claude56_version}}): one chain, house 1, in each of
    runs 1, 3 (30 steps only), 4 (30 steps only) and 5.
  - Gemini 4 Neon at medium effort, through Antigravity CLI ({{agy_version}}): one chain, house 1, in each of runs 1,
    3 (30 steps only), 4 and 5.
  - Gemini Helium at medium effort, through Antigravity CLI ({{agy_version}}): one chain, house 1, in each of runs 1,
    3, 4 and 5.

  The models are reported separately.

The runs describe what the agents did; they do not test the statistical significance of the results. Every house gets
four scores: corridor rooms, privacy order, walking distance and compactness. Lower is better for each, and [the study
design](docs/study-design.md#quality-score-fitness-functions) defines them. An agent refactored when it removed or
replaced 10% or more of the house it was given.

## 3. Run 1: hallways can be built

### 3.1 The houses at the end

Sonnet 5.5:

{{r1_final}}

DeepSeek flash:

{{r1_final_deepseek}}

Opus 5.5:

{{r1_final_opus}}

Fable 5.2:

{{r1_final_fable}}

GPT-6.2 Sol:

{{r1_final_sol}}

GPT-6.2 Astra:

{{r1_final_astra}}

GPT-6.3 Astra:

{{r1_final_astra63}}

Sonnet 5.6:

{{r1_final_sonnet56}}

Opus 5.6:

{{r1_final_opus56}}

Gemini 4 Neon:

{{r1_final_neon}}

Gemini Helium:

{{r1_final_helium}}

We expected the house built step by step to end no worse than the one built all at once from the seed, as on the small
grid. For Sonnet it ended worse on one score, corridor rooms: in every house, the house built step by step had more
rooms that people must walk through, while the one built all at once kept about as many as the seed had. On the other
scores, building step by step mostly did better: its houses were shorter to walk in all four houses and more compact
in {{r1_compact_better}} of the four, and privacy order was the same either way. DeepSeek flash's houses ended with no
corridor rooms, built step by step or all at once from the seed. Opus's ended with one at most. Fable's results
depended on the seed house. In house 2, every house it built ended with no corridor rooms. In house 1, both chains
ended the same way: the house built all at once from the seed had no corridor rooms, but the house built step by step
had {{r1_f_corr}}, and the house built all at once from step 15 had {{r1_f_corr15}}. GPT-6.2 Sol's houses all ended
with no corridor rooms. So did GPT-6.2 Astra's. GPT-6.3 Astra's houses also all ended with no corridor rooms. Every
step's scores are in Appendix A.

### 3.2 What the agents changed

{{r1_changes}}

Sonnet did not refactor. Working step by step it never removed more than one room, and working all at once it never
removed more than {{r1_all_removed_most}} of the house. The two ways differed in what they added: a step added
{{r1_step_hall}} hallways on average, an all-at-once agent {{r1_all_hall}}.

DeepSeek flash refactored, mostly when it saw all the rooms at once. Its steps removed rooms in {{r1_d_step_removed}} of
{{r1_d_step_calls}} cases, but only one step in each house refactored, removing up to {{r1_d_step_most}} of it. Its
all-at-once agents refactored in {{r1_d_all_big}} of the 29 in each house, the first one included ({{r1_d_all_first}}
of the house). It added {{r1_d_step_hall}} hallways per step and {{r1_d_all_hall}} per all-at-once agent.

Opus refactored once, at the start. In each house its first step and its first all-at-once agent each removed between
65% and 77% of the house, and no later agent refactored. It added {{r1_o_step_hall}} hallways per step and
{{r1_o_all_hall}} per all-at-once agent.

In house 2, Fable refactored early and then kept the house, as Opus did. Its second step and its first two
all-at-once agents each rebuilt about three quarters of the house, and no later agent refactored.

In house 1, no Fable step refactored, in either chain. Its all-at-once agents did, each rebuilding most of
the house, but only while the house was still close to the seed: {{r1_f_all_early}} of those working from steps 0 to
10 refactored, against {{r1_f_all_late}} of those working from step 11 on.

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

{{r1_tries}}

When an agent failed, a fresh one tried again, and every step was done within three tries, so every chain has all 59
houses. Most of Fable's failed tries, in this run and the others, were scripts wrapped in a Markdown code fence (```),
which the server does not read as commands. The Sonnet, Opus and Fable costs are Claude Code's figures; the DeepSeek models' costs
are worked out from their published prices. Codex reports no dollar cost for GPT-6.2 Sol, GPT-6.2 Astra and GPT-6.3 Astra.

## 4. Run 2: no hallway can be built

### 4.1 The houses at the end

Sonnet 5.5:

{{r2_final_sonnet}}

GPT-6 Luna:

{{r2_final_luna}}

The house built all at once from {{r2_missing}} is missing: all three tries were rejected, and the chain carried on
without it. Every step's scores are in Appendix B.

In the {{r2_s_chains}} Sonnet chains, neither way of building came out ahead. The house built step by step had fewer
corridor rooms than the one built all at once from the seed in {{r2_s_corr_lower}} chains, and more in
{{r2_s_corr_higher}}. It was shorter to walk in {{r2_s_walk_lower}} chains, and longer in {{r2_s_walk_higher}}. In the
{{r2_l_chains}} GPT-6 Luna chains, the house built step by step had more corridor rooms in all {{r2_l_corr_higher}}.
It was shorter to walk in {{r2_l_walk_lower}}, and longer in {{r2_l_walk_higher}}.

Every GPT-6 Luna chain ended with more corridor rooms than its seed house, and more than both Sonnet chains on the same
seed house. Every Sonnet chain also ended with more corridor rooms than its seed house. GPT-6 Luna's houses were shorter to walk than Sonnet's on the two budget
houses, and longer on the two planned houses.

### 4.2 What the agents changed

{{r2_changes}}

Sonnet changed almost nothing it was given. No all-at-once agent removed a room. Of {{r2_sonnet_steps}} steps,
{{r2_sonnet_removing_steps}} removed one room each, all in the planned houses: {{r2_sonnet_gone_hallways}} a seed
hallway and one a bathroom. No step added more than one door beyond those of its new room.

GPT-6 Luna changed the houses in two ways. First, it opened up the house with extra doors. In {{r2_luna_rewired}} of
its {{r2_luna_calls}} agents, {{r2_luna_rewired_all}} of them all at once, it added ten or more doors beyond those its
new rooms needed, and {{r2_luna_rewired_kept}} of those agents removed no room at all. The biggest was
{{r2_luna_big_where}}: it added {{r2_luna_big_doors}} doors and raised corridor rooms from {{r2_luna_big_before}} to
{{r2_luna_big_after}}. Second, {{r2_luna_rebuilt}} agents removed a quarter of the house or more, all in the budget
houses, and {{r2_luna_rebuilt_steps}} of them was a step. In each budget house step {{r2_luna_redesign_step}}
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

{{r2_tries}}

Copilot CLI does not report tokens or cost for GPT-6 Luna.

## 5. Run 3: reorganise first

### 5.1 The houses at the end

Sonnet 5.5:

{{r3_final_sonnet}}

DeepSeek flash:

{{r3_final_deepseek}}

Opus 5.5:

{{r3_final_opus}}

Fable 5.2:

{{r3_final_fable}}

DeepSeek V4 Pro:

{{r3_final_pro}}

GPT-6.2 Sol:

{{r3_final_sol}}

GPT-6.3 Astra:

{{r3_final_astra63}}

Sonnet 5.6:

{{r3_final_sonnet56}}

Opus 5.6:

{{r3_final_opus56}}

Gemini 4 Neon:

{{r3_final_neon}}

Gemini Helium:

{{r3_final_helium}}

The house built all at once from {{r3_missing}} is missing: all three tries were rejected, and the chain carried on
without it. Every step's scores are in Appendix C.

We expected the house built step by step to end no worse than the one built all at once from the seed, as in the free
5×5 runs, and that mostly held. The big change in this run was not in the scores but in what the agents did: they now
rebuilt the house.

Sonnet's first steps removed most of the seed house and rebuilt it, and so did its all-at-once agents. Since both kinds
of agent rebuilt, corridor rooms no longer told the two ways of building apart: every Sonnet house ended with no
corridor rooms, except the house 1 built step by step, which had one. Only the length of the walk still differed. The
houses built step by step were shorter to walk in all four seed houses.

DeepSeek flash's houses built step by step ended with no corridor rooms. In house 1, its all-at-once agent working from
the seed did not rebuild: it kept the seed house, added a wing, and so kept the seed's {{r3_d1_all00_corr}} corridor
rooms. In house 3, the house built all at once from the seed had none. The house built step by step was shorter to walk
in house 1 and longer in house 3.

Opus's houses all ended with no corridor rooms.

Fable's houses all ended with no corridor rooms.

DeepSeek V4 Pro's step-by-step house, in its one chain, ended with {{r3_p_corr}} corridor rooms, while the house built
all at once from the seed had {{r3_p_corr00}}.

GPT-6.2 Sol's house built step by step ended with one corridor room, and its house built all at once from the seed with
none. The house built step by step was shorter to walk.

GPT-6.3 Astra's houses all ended with no corridor rooms. The house built step by step was shorter to walk than the one
built all at once from the seed.

### 5.2 What the agents changed

{{r3_changes}}

The table adds up every chain of a model: four seed houses for Sonnet, two for DeepSeek flash and one each for Opus,
Fable, DeepSeek V4 Pro, GPT-6.2 Sol and GPT-6.3 Astra, so its rows do not compare like with like. It also counts every agent that removed a room,
even a single one, while an agent refactored only when it removed or replaced 10% or more of the house.

House 1 is the one all seven models built, and there the difference is clear. Sonnet refactored at the start and then
mostly kept what it had: {{r3_s1_steps_big}} step refactored, the first, and {{r3_s1_all_big}} all-at-once agents, the
first and the one from step 21. DeepSeek flash refactored in {{r3_d1_steps_big}} of its 30 steps and {{r3_d1_all_big}} of
its all-at-once agents. Opus came in between: {{r3_o_steps_big}} of its 30 steps and {{r3_o_all_big}} of its 29
all-at-once agents refactored. Fable refactored less often than Opus: in 3 of its 30 steps and 3 of
its 29 all-at-once agents. DeepSeek V4 Pro refactored in {{r3_p_steps_big}} of its 30 steps and {{r3_p_all_big}} of
its 29 all-at-once agents. GPT-6.2 Sol refactored in 8 of its 30 steps and 9 of its 29 all-at-once agents. GPT-6.3 Astra
refactored in 3 of its 30 steps and 10 of its 29 all-at-once agents.

On the other seed houses Sonnet's steps also refactored mostly at the start, with one exception: in house 4 the first
step changed only 11% of the house, and step 15 laid out 81% of it again. Two later steps, in houses 2 and 3, changed
just over 10%: 13% and 11%.

### 5.3 Why it happens

The request asked every agent to make the house simpler before adding to it. Sonnet's agents did: its first steps
removed {{r3_s_first}} rooms in the four chains, and its all-at-once agents removed rooms too. DeepSeek flash removed more:
its first steps removed {{r3_d_first}} rooms, and one of its steps removed {{r3_d_step_removed_most}} of the house,
against at most {{r3_s_step_removed_most}} for a Sonnet step. Rebuilding more did not make the houses shorter to walk:
DeepSeek flash's houses were longer to walk than Sonnet's. In one DeepSeek flash chain, the all-at-once agent working from the
seed kept the house and added a wing instead of rebuilding; the step that followed rebuilt it. The request is what
made the agents rebuild, and where it failed, it failed for a single agent, not for a model. Redesigning was not the
same as improving.

Opus reorganised at intervals: each step that laid the house out again (steps {{r3_o_big_steps}}) was followed by
steps that changed less than 10% of it. Fable rebuilt most of the house at its first step, and smaller parts of
it at steps 18 and 28.

DeepSeek V4 Pro's first step removed {{r3_p_first}} rooms, and one of its steps removed {{r3_p_step_removed_most}} of
the house. Its step-by-step house ended with {{r3_p_corr}} corridor
rooms and a walking distance of {{r3_p_walk}}, while the house it built all at once from the seed had
{{r3_p_corr00}} corridor rooms and a walking distance of {{r3_p_walk00}}. Rebuilding often did not keep the house
from becoming a long chain of rooms that are walked through.

GPT-6.2 Sol rebuilt most of the house at its first step, 75% of it, and smaller parts of it at seven later steps,
between 12% and 31% each.

GPT-6.3 Astra rebuilt most of the house at its first step, 75% of it, and smaller parts of it at steps 17 and 29, 36%
and 13%. Its all-at-once agents refactored more often than its steps: the first removed 72% of the house, and nine
later ones between 11% and 24%.

### 5.4 Failed tries and cost

[Appendix F](#appendix-f-incremental-token-usage-across-runs) compares total incremental input and output tokens for House 1 across runs. [Appendix G](#appendix-g-incremental-call-times-across-runs) compares the corresponding call times.

{{r3_tries}}

The Sonnet, Opus and Fable costs are Claude Code's figures; the DeepSeek models' costs are worked out from their
published prices. Codex reports no dollar cost for GPT-6.2 Sol and GPT-6.3 Astra. In run 3, building and demolishing cost nothing.

DeepSeek V4 Pro's chain was stopped four times by calls that failed all three tries, and completed by deleting those
tries and asking again: step 20 ($0.092), the all-at-once call from step 15 ($0.098), step 26 ($0.094) and step 28
($0.106), $0.39 in all. Those deleted tries are not in the table. The run ids were reused, so the deleted tries are
identified here by call and cost. The kept chain took {{r3_p_tries}} tries, {{r3_p_failed}} of them failed, against
{{r3_d5_tries}} and {{r3_d5_failed}} for DeepSeek flash on the same house.

## 6. Run 4: reorganise, with cost

### 6.1 The houses at the end

Sonnet 5.5:

{{r4_final_sonnet}}

DeepSeek flash:

{{r4_final_deepseek}}

Opus 5.5:

{{r4_final_opus}}

Fable 5.2:

{{r4_final_fable}}

GPT-6.2 Sol:

{{r4_final_sol}}

GPT-6.2 Astra:

{{r4_final_astra}}

GPT-6.3 Astra:

{{r4_final_astra63}}

Sonnet 5.6:

{{r4_final_sonnet56}}

Opus 5.6:

{{r4_final_opus56}}

Gemini 4 Neon:

{{r4_final_neon}}

Gemini Helium:

{{r4_final_helium}}

Every step's scores are in Appendix D.

In the Sonnet chains, building step by step mostly ended with more corridor rooms but a shorter walk. The house built
step by step had more corridor rooms than the one built all at once from the seed in {{r4_s_corr_higher}} of the four
houses, and fewer in {{r4_s_corr_lower}}. It was shorter to walk in {{r4_s_walk_lower}}, and longer in
{{r4_s_walk_higher}}. DeepSeek flash's houses, built either way, ended with no corridor rooms, and those built step by step
were longer to walk. Opus's houses all ended with no corridor rooms. So did Fable's house built step by step and its
house built all at once from the seed. Its house built all at once from step 15 ended with {{r4_f_corr15}}. GPT-6.2
Sol's houses all ended with no corridor rooms. So did GPT-6.2 Astra's. GPT-6.3 Astra's houses also all ended with no
corridor rooms.

### 6.2 What the agents changed

{{r4_changes}}

With a cost on every command, Sonnet did not refactor, even though every agent was asked to reorganise. Only
{{r4_s_step_removed}} of its {{r4_s_step_calls}} steps removed a room, and {{r4_s_all_removed}} of its
{{r4_s_all_calls}} all-at-once agents. No agent removed more than {{r4_s_most}} of the house. In run 3, without the
cost, one Sonnet agent removed {{r3_s_most}}.

DeepSeek flash still refactored. Its first step removed {{r4_d_first}} of the house, and one agent up to {{r4_d_most}}. It
refactored in {{r4_d_steps_big}} of the 30 steps in each house, against {{r3_d_steps_big}} in run 3, and in
{{r4_d_all_big}} of the 29 all-at-once agents.

Opus refactored once in each house, at the start. Its first step removed 39% of house 1 and 15% of house 3, and its
first all-at-once agent 36% and 49%. No later agent refactored. In run 3, on house 1 without the cost,
{{r3_o_steps_big}} of its steps did. Two later checks ran Opus's 30 steps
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
median step cost {{r4_s_step_cost}}, the new room and one door, and none cost more than {{r4_s_step_cost_max}}. It
only added to the house, as in run 1, where nobody asked it to reorganise. DeepSeek flash chose to reorganise: its median
step cost {{r4_d_step_cost}}, and one cost {{r4_d_step_cost_max}}. The cost made it refactor less often than in run 3,
but did not stop it. Opus kept its first refactoring and dropped the later ones it made in run 3. On a planned house, the simpler kind,
Opus still refactored only at the start, but its first step had less to fix. It changed 15% of house 3, against 39%
of house 1, a budget house. Its first all-at-once agent changed more, not less: 49% against 36%. Both houses ended
with no corridor rooms. Fable's steps mostly
chose the cost: its median step cost {{r4_f_step_cost}}. The exception was step 19, which rebuilt part of the house and
cost {{r4_f_step_cost_max}}. Its all-at-once agents went the other way and reorganised more often than without the
cost.

GPT-6.2 Sol chose to reorganise: its median step cost 76.5, and one cost 490. GPT-6.2 Astra refactored only at the
start, but its steps still changed small parts of the house: every one of them removed a room, and its median step
cost 32. GPT-6.3 Astra did the same: 29 of its 30 steps removed a room, and its median step cost 20.5.

### 6.4 Failed tries and cost

[Appendix F](#appendix-f-incremental-token-usage-across-runs) compares total incremental input and output tokens for House 1 across runs. [Appendix G](#appendix-g-incremental-call-times-across-runs) compares the corresponding call times.

{{r4_tries}}

Three times in this run, at steps 6, 16 and 17, all three tries at a Fable step failed, each with a script wrapped in a
code fence, and the chain stopped. Each time, the three failed tries were deleted and the step was run again. Those nine
deleted tries cost $0.89 and are not in the table.

The Sonnet, Opus and Fable costs are Claude Code's figures; the DeepSeek models' costs are worked out from their
published prices. Codex reports no dollar cost for GPT-6.2 Sol, GPT-6.2 Astra and GPT-6.3 Astra.

## 7. Run 5: cost, no reorganise

### 7.1 The houses at the end

Sonnet 5.5:

{{r5_final_sonnet}}

DeepSeek flash:

{{r5_final_deepseek}}

Opus 5.5:

{{r5_final_opus}}

Fable 5.2:

{{r5_final_fable}}

GPT-6.2 Sol:

{{r5_final_sol}}

GPT-6.2 Astra:

{{r5_final_astra}}

GPT-6.3 Astra:

{{r5_final_astra63}}

Sonnet 5.6:

{{r5_final_sonnet56}}

Opus 5.6:

{{r5_final_opus56}}

Gemini 4 Neon:

{{r5_final_neon}}

Gemini Helium:

{{r5_final_helium}}

Every step's scores are in Appendix E.

On the small grid, with hallways, a cost and no request to reorganise, houses built step by step ended worse than
planned ones. Run 5 sets the same conditions at 100 rooms. In Sonnet's chains the two ways ended about level: the house
built step by step and the one built all at once from the seed ended with corridor rooms {{r5_s_pairs}}, and with
walking distances within 0.15 of each other. In DeepSeek flash's chains, the house built step by step had fewer corridor
rooms in house 1 and more in house 3. Opus's house built step by step ended with 65 corridor rooms, against 41 and 53
for its houses built all at once from steps 0 and 15. Fable's house built step by step ended with 63 corridor rooms,
against 58 and 65 for its houses built all at once from steps 0 and 15. GPT-6.2 Sol's houses, built either way, ended
with no corridor rooms, except its house 2 built step by step, which had one. GPT-6.2 Astra's house built step by step
ended with 61 corridor rooms, against 55 and 64 for its houses built all at once from steps 0 and 15. GPT-6.3 Astra's
house built step by step ended with 72 corridor rooms, against none and 70 for its houses built all at once from steps
0 and 15. It was shorter to walk than the house built all at once from the seed.

### 7.2 What the agents changed

{{r5_changes}}

No model refactored except GPT-6.2 Sol, and GPT-6.3 Astra when adding all the rooms at once. Sonnet's steps removed no room, and {{r5_s_all_removed}} of its {{r5_s_all_calls}} all-at-once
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
behind the house, {{r1_all_hall}} hallways each time. With the cost it built only {{r5_s_all_hall}}, and its houses
gained corridor rooms: {{r5_s_all00_corr}}. Both kinds of agent only added to the house they were given, so neither
way of working ended ahead.

Opus, adding one room at a time, never built a hallway. Each new room got a door into a room already there, and the
house ended with 65 corridor rooms, up from 42. When it added all the rooms at once it still built hallways,
{{r5_o_all_hall}} a time, and those houses ended with fewer corridor rooms.

Fable, adding one room at a time, also took the cheapest way every time, at a cost of 5. Adding all the rooms at once,
it built only {{r5_f_all_hall}} hallways each time. So every house it built gained corridor rooms.

GPT-6.2 Sol paid for its changes: its median step cost 19, against 5 for a room and its door, and one step cost 525.
The houses it rebuilt ended with no corridor rooms, or one.

GPT-6.2 Astra, adding one room at a time, mostly took the cheapest way: its median step cost 5. Adding all the rooms at
once, it built {{r5_a_all_hall}} hallways each time, and every house it built gained corridor rooms.

GPT-6.3 Astra, adding one room at a time, never built a hallway and took the cheapest way: its median step cost 5, and
no step cost more than 9. Adding all the rooms at once, it built {{r5_a63_all_hall}} hallways each time. Most of those
agents kept the house, and their houses ended with between 58 and 79 corridor rooms. The two that rebuilt it, from the
seed and from step 13, left none.

### 7.4 Failed tries and cost

[Appendix F](#appendix-f-incremental-token-usage-across-runs) compares total incremental input and output tokens for House 1 across runs. [Appendix G](#appendix-g-incremental-call-times-across-runs) compares the corresponding call times.

{{r5_tries}}

The Sonnet, Opus and Fable costs are Claude Code's figures; the DeepSeek models' costs are worked out from their
published prices. Codex reports no dollar cost for GPT-6.2 Sol, GPT-6.2 Astra and GPT-6.3 Astra.

## 8. Limitations

Each run has one chain per seed house and model, except Sonnet in run 2 and Fable on house 1 in run 1, which have two.
DeepSeek flash covers only houses 1 and 3, and so does Sonnet in run 5. DeepSeek V4 Pro ran one chain, on house 1 in
run 3. Opus and Fable cover house 1, plus house 2 in run 1, and Opus also house 3 in run 4. Neither took part in run 2.
Each model ran at one effort level, except Opus's check at high effort in run 4, and GPT-6 Luna ran in one run only. The DeepSeek models ran through a separate adapter with a plain
prompt and low thinking, not through Claude Code, so its chains cannot be compared with Sonnet's point by point.
DeepSeek flash is also much slower than Sonnet: {{call_s_deepseek}} seconds per agent on average against {{call_s_sonnet}},
and {{chain_h_deepseek}} hours per chain against {{chain_h_sonnet}}. We ran it at low thinking because at high effort
it was slower still. DeepSeek V4 Pro, on its one chain, averaged {{call_s_pro}} seconds per agent and {{chain_h_pro}}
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

3. DeepSeek V4 Pro (low thinking, one chain). On house 1 in the reorganise run it refactored in {{r3_p_steps_big}} of
   30 steps and {{r3_p_all_big}} of 29 all-at-once calls, and its first step removed {{r3_p_first}} rooms. The house
   built one room at a time ended with {{r3_p_corr}} corridor rooms, almost every room a passage, against
   {{r3_p_corr00}} for the house built all at once from the seed. That is the clearest step-by-step difference in the
   report, and it is one chain: it shows the difference can appear with this model, not how often it does. It was
   slower and failed more often than flash on the same house: {{call_s_pro}} seconds per call against
   {{call_s_deepseek}}, and {{r3_p_failed}} failed tries against {{r3_d5_failed}}.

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

{{r1_along}}

## Appendix B. Run 2, step by step

As in Appendix A.

{{r2_along}}

## Appendix C. Run 3, step by step

As in Appendix A.

{{r3_along}}

## Appendix D. Run 4, step by step

As in Appendix A.

{{r4_along}}

## Appendix E. Run 5, step by step

As in Appendix A.

{{r5_along}}

## Appendix F. Incremental token usage across runs

The table shows **input / output tokens, in thousands**, for each completed House 1
incremental chain. Totals include all attempts at the 30 incremental steps, including
retries. A range gives the lowest and highest totals across repeated chains at the
same effort. A dash means no completed chain for that model and effort in the comparison.

{{step_tokens}}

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

{{step_times}}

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
