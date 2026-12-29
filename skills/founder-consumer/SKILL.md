---
name: founder-consumer
description: >-
  The consumer panel. Spins up a swarm of simulated buyer agents (default 100,
  --quick for 20) via Antigravity's run_workflow engine with strict JSON Schema
  validation and budget caps, trained on the user's target customer across
  income, age, buying behaviour, and objections. Shows every buyer the same
  pitch and tallies buy rates by segment, verbatim pass reasons, what would flip
  a no, and price answers for founder-pricing. Use when the user says "would
  people buy this", "test it on customers", "run the consumer panel", "simulate
  buyers", "who is my customer", or "validate demand".
---

# founder-consumer

Instead of guessing whether people will buy, you ask a hundred of them, each
agent playing a specific buyer drawn from your target customer. You are the
moderator. You never answer for a buyer.

Apply this skill with any options the user mentioned (`--quick` for 20 buyers,
`--n <count>`, `--seed <int>`, `--model flash|flash_lite`, or `--direct` for
manual subagent waves instead of `run_workflow`).

## Paths & Output Directory

- Compute `<plugin-root>` from the directory containing this `SKILL.md`
  (`<plugin-root>/skills/founder-consumer/SKILL.md` -> `<plugin-root>`).
- Bookkeeping tool: `<plugin-root>/skills/founder-consumer/panel.py`
- Dynamic workflow engine: `<plugin-root>/skills/founder-consumer/run_panel.py`
- Customer example: `<plugin-root>/skills/founder-consumer/customer.example.json`
- Pitch example: `<plugin-root>/skills/founder-consumer/pitch.example.md`
- Output directory (`<founder-dir>`):
  - If a workspace is open, use `<workspace>/founder/`.
  - If no workspace is open, use `~/.gemini/antigravity/scratch/<business-slug>/founder/`.
- Panel state lives in `<founder-dir>/panel/`.

Below, `PANEL` means:

```powershell
python "<plugin-root>/skills/founder-consumer/panel.py" --dir "<founder-dir>/panel"
```

## Step 1: the target customer

Write `<founder-dir>/customer.json` (shape:
`<plugin-root>/skills/founder-consumer/customer.example.json`):

- `business`, and `target`: who the customer is, in one specific line.
- `segments`: 2 to 4 groups with a `share` and an `income` range `[low, high]`.
- `behaviours`: 4 to 8 buying behaviours with a `share` and a `how` line (daily
  regular, deal hunter, reads every review, loyal to a competitor...).
- `objections`: the 4 to 8 doubts this kind of buyer really has.
- `habits` (optional): everyday context lines that make a buyer concrete.

Ground it in something real. Use what the user knows about their customers, and
if `/founder-competitors` ran, the complaints in `<founder-dir>/competitors.md`.
If the user has real customer data (interviews, reviews, survey answers), prefer
it to your guesses and say which parts are guesses. Show the user the profile in
a few lines and confirm before dealing (via `ask_question` or a quick check): a
wrong customer makes the whole panel wrong.

## Step 2: the pitch

Write `<founder-dir>/pitch.md`: what a buyer would actually see. The product,
the price, where and how to get it, any opening offer. Three to six plain lines,
no superlatives, nothing the business cannot deliver. Every buyer sees exactly
this.

## Step 3: deal and run

First initialize the deterministic persona cards:

```powershell
python "<plugin-root>/skills/founder-consumer/panel.py" --dir "<founder-dir>/panel" init --customer "<founder-dir>/customer.json" --pitch "<founder-dir>/pitch.md" --n 100
```

Use `--n 20` when the user asks for `--quick` (and pass `--seed <S>` if
re-testing an updated offer against the exact same personas).

Before a 100-buyer run, tell the user it runs 100 simulated buyer agents (using
`flash_lite` by default to keep quota light) and suggest `--quick` (20 buyers)
for a fast first look unless they explicitly asked for 100.

### Path A: Dynamic Workflow (`run_workflow`, Default)

Run `<plugin-root>/skills/founder-consumer/run_panel.py` via `run_workflow`:

- `ScriptPath`: `"<abs-plugin-root>/skills/founder-consumer/run_panel.py"`
- `Description`: `"Consumer panel (<n> simulated buyers)"`
- `Args`:
  ```json
  {
    "plugin_root": "<abs-plugin-root>",
    "panel_dir": "<abs-founder-dir>/panel",
    "buyer_model": "flash_lite",
    "wave_size": 10,
    "max_retries": 1
  }
  ```

`run_panel.py` runs chunked waves of 10 buyers with strict JSON Schema
validation via `finish` (zero malformed JSON, zero file-approval prompts),
isolates individual buyer failures so one error never cancels a wave,
checkpoints every valid answer immediately to `<founder-dir>/panel/answers/`,
caps spend with `with_budget()`, retries stragglers once, and runs `panel.py`'s
exact `tally()` to produce `<founder-dir>/panel/results.md` and `results.json`.

If the user passes `--model flash` (for higher-nuance reasoning), set
`"buyer_model": "flash"`.

### Path B: Direct Subagent Waves (`--direct` Fallback)

Only use this if the user explicitly requests `--direct` or `run_workflow` is
unavailable:

```powershell
python "<plugin-root>/skills/founder-consumer/panel.py" --dir "<founder-dir>/panel" prompts --wave 10
```

For each wave, send one turn with parallel `invoke_subagent` calls:

- `TypeName`: `"founder-buyer"` (or `"self"` if not yet registered)
- `Model`: `"flash"` (or `"flash_lite"`)
- `Role`: `"Panel Buyer <id>"`
- `Prompt`: `"Read <brief path> and follow it exactly. It is your whole brief."`

Wait for the wave before starting the next. After the last wave:

```powershell
python "<plugin-root>/skills/founder-consumer/panel.py" --dir "<founder-dir>/panel" check
python "<plugin-root>/skills/founder-consumer/panel.py" --dir "<founder-dir>/panel" prompts --wave 10
python "<plugin-root>/skills/founder-consumer/panel.py" --dir "<founder-dir>/panel" tally
```

If a direct buyer printed its JSON in its reply instead of writing the file,
file its own reply via PowerShell pipe (`Get-Content reply.txt -Raw | python "<plugin-root>/skills/founder-consumer/panel.py" --dir "<founder-dir>/panel" save <id>`).
`save` refuses anything that is not a valid answer. A buyer that fails twice is
left out and counted in the results. Never write an answer for a buyer yourself.

## Step 4: read it to the user

Read `<founder-dir>/panel/results.md` and give the user:

1. The headline: "40 buy / 60 pass" and the buy rate.
2. Who buys and who doesn't: the segment and behaviour rows that differ most.
3. Why they pass: the top three reasons with one quote each, as written.
4. What would flip a no: the most repeated answers.
5. One sentence on what to change before spending money, and which skill does it
   (`/founder-pricing`, `/founder-offer`, `/founder-marketing`).

## Honest limits, say them once

These are simulated buyers. They are good at surfacing objections, segments, and
wording you had not thought of, and bad at predicting real conversion: language
models lean agreeable, so treat the buy rate as an upper bound. Confirm the big
calls with real people (a waitlist, a pre-sale, a landing page with a price)
before signing anything. Do not present panel quotes as customer testimonials.

## Output

`<founder-dir>/customer.json`, `<founder-dir>/pitch.md`, and
`<founder-dir>/panel/` (cards, briefs, answers, `results.md`, `results.json`).
Next: `/founder-pricing` reads the price answers; `/founder-offer` and
`/founder-marketing` read the objections.
