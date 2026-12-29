---
name: founder-board
description: >-
  Your board of directors. Puts a business idea in front of a three-member board,
  each a parallel Antigravity subagent reading the idea through one published
  framework: the Offers lens (from Alex Hormozi's $100M Offers), the Monopoly
  lens (from Peter Thiel's Zero to One), and the Product lens (from Walter
  Isaacson's biography of Steve Jobs). Each member scores the idea, names the
  risks that would kill it, and votes fund, fund with conditions, or pass.
  Also supports an optional --council bridge to run a deeper multi-round debate
  with the Antigravity Council plugin. Use when the user says "test my business
  idea", "would this work", "pressure-test this", "what would a board say", "is
  this a good business", or starts the founder pack on a new idea.
---

# founder-board

The first meeting. Before anyone builds a website or signs a lease, a board
tears the idea apart from distinct angles and votes.

Apply this skill to the business idea and any flags (such as `--council`) the
user provided in their prompt or earlier in the conversation.

## Paths & Output Directory

- Compute `<plugin-root>` from the directory containing this `SKILL.md`
  (`<plugin-root>/skills/founder-board/SKILL.md` -> `<plugin-root>`).
- Lens definitions: `<plugin-root>/skills/founder-board/lenses.md`
- Output directory (`<founder-dir>`):
  - If a workspace is open, use `<workspace>/founder/`.
  - If no workspace is open, use `~/.gemini/antigravity/scratch/<business-slug>/founder/`
    (on Windows: `C:\Users\<user>\.gemini\antigravity\scratch\<business-slug>\founder\`).

## The rule about the three names

The lenses are summaries of **published frameworks**, nothing more. The board
members are not those people, never speak as them, never quote them, and never
claim they would endorse anything. Write "the Offers lens", never "Alex Hormozi
says". If the user asks what one of them really thinks, say you can only apply
their public frameworks.

## Step 0: the idea file

Everything in the founder pack reads `<founder-dir>/idea.md`. If it does not
exist, write it now from the conversation:

```markdown
# <business name, or a working name>

- What it is: one sentence.
- Who it is for: the target customer, as specific as the user can make it.
- What it sells, at what price: the core product and its price.
- Where and how: city or online, how customers find it, how it is delivered.
- Budget and constraints: money, time, skills, anything already decided.
```

If the name, target customer, product, or price is missing, batch at most three
concise questions in one `ask_question` call (or one short message for open-ended
inputs), then write the file. Do not invent a budget, a market size, or a
competitor.

## Step 1: brief the board

Write `<founder-dir>/board/brief.md`: the idea file plus anything else the user
said that a stranger would need. **Subagents cannot see this conversation**, so
the brief must stand on its own. Do not add your own opinion of the idea to it.

## Step 2: convene

Choose **Path A (default)** unless the user passed `--council`.

### Path A: Built-in 3-Lens Board (Default)

Launch three parallel `invoke_subagent` calls in **one single turn**, one per
lens (`offers`, `monopoly`, `product`):

- `TypeName`: `"founder-board-member"` (if this plugin was just installed and
  `founder-board-member` is not yet registered in the current session, fall back
  to `TypeName: "self"` and prepend `Read <plugin-root>/agents/founder-board-member.md and follow it strictly.`)
- `Role`: `"Offers Lens Reviewer"`, `"Monopoly Lens Reviewer"`, `"Product Lens Reviewer"`
- `Prompt`: Pass the exact absolute paths:
  `Read <founder-dir>/board/brief.md and <plugin-root>/skills/founder-board/lenses.md. Apply ONLY the <lens> lens, and write your memo to <founder-dir>/board/<lens>.md.`

Each memo follows this shape:

```markdown
# <Lens> lens
Score: <1-10> | Vote: FUND / FUND IF / PASS
## What is strong
## What would kill it (the top 3, most dangerous first)
## The questions I would ask the founder
## If FUND IF: the conditions
```

After all three subagents report back, proceed to Step 3.

### Path B: Optional `--council` Bridge (`/founder-board --council [flags]`)

Use this when the user passes `--council` (optionally with Council flags like
`--quick`, `--workflow`, or `--seats hormozi,buffett,bezos`).

1. Check whether the Antigravity `/council` skill is available in your loaded
   skills or installed at `~/.gemini/config/plugins/council/skills/council/SKILL.md`.
2. **If `/council` is not installed**: tell the user plainly that `--council`
   requires the optional [Antigravity Council](https://github.com/cognyv/antigravity-council)
   plugin, share the one-line install command
   (`git clone https://github.com/cognyv/antigravity-council.git ~/.gemini/config/plugins/council`),
   and offer to run Path A (the built-in 3-lens board) right now instead.
3. **If `/council` is installed**:
   - Frame three labeled options from `<founder-dir>/idea.md`:
     - `A`: Launch the business as pitched
     - `B`: Launch with narrowed or adjusted price, offer, or scope
     - `C`: Pass / do not launch
   - Read and execute the `/council` skill on `<founder-dir>/board/brief.md`,
     passing through any extra flags the user supplied (`--quick`, `--workflow`,
     `--seats ...`, `--all`).
   - Once `/council` writes its `verdict.md` and `verdict.json`, translate the
     Council outcome into `<founder-dir>/board.md` so all downstream
     `founder-*` skills read it seamlessly:
     1. **Mapped Vote & Score**: Map `GO` -> `FUND`, `GO WITH CONDITIONS` or
        `RESHAPE` -> `FUND IF`, and `WAIT` or `DON'T DO IT` -> `PASS`. Include
        the Council's weighted option score, confidence, spread, any Ruin Cap or
        One-Way Door Cap overrides, and a link to the Council session's
        `verdict.md`.
     2. **Shared Risks & Ruin Flags**: Summarize top risks, key cruxes
        (`fights`), minority dissent (`minority`), and `kill_criteria`.
     3. **Conditions Checklist**: Merge Council `conditions`, `cheapest_test`,
        and `next_steps` into a concrete checklist that `/founder-cfo`,
        `/founder-consumer`, `/founder-pricing`, `/founder-offer`, and
        `/founder-launch` can verify.
     4. **Strongest Version**: One paragraph capturing the Council's `call` and
        winning option.
     5. Note clearly that this board review was run via `/council` (simulated
        advisors grounded in public work, not endorsements by the real people).

## Step 3: the chair's summary (Path A)

Read the three memos (`<founder-dir>/board/offers.md`, `monopoly.md`,
`product.md`) and write `<founder-dir>/board.md`:

1. The vote, e.g. "2 fund if, 1 pass", and the average score.
2. The risks more than one member raised: these go first.
3. Every condition, merged, as a checklist the rest of the pack can tick off
   (the CFO, the consumer panel, and pricing will test most of them).
4. One paragraph: the strongest version of this business the board can see. It
   may differ from what the user pitched; say so plainly.

Keep the members' disagreements. A board that agrees on everything was not doing
its job.

## Rules

- Score the business, not the founder.
- No made-up facts. If a lens needs a number nobody has yet (market size, cost
  of acquiring a customer), name it as an open question and say which skill
  answers it (`/founder-competitors`, `/founder-consumer`, `/founder-cfo`).
- A PASS is a result, not a failure. Say it plainly.

## Output

`<founder-dir>/idea.md`, `<founder-dir>/board/` (brief and memos), and
`<founder-dir>/board.md`. Then say the vote in one line and suggest the next
step: `/founder-competitors` to see who is already there, or `/founder-consumer`
to put it in front of simulated buyers.

## Where the pack goes next

```text
board -> competitors -> consumer -> pricing -> offer -> cfo -> marketing -> brand -> ops -> launch -> plan
```

Every skill can also run on its own; each reads whatever is already in
`<founder-dir>/`.
