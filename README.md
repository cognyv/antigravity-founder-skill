<p align="center">
  <img src="assets/logo.svg" alt="Founder Skill Plugin Icon" width="96" height="96" />
</p>

# Antigravity Founder Skill

**Eleven free Antigravity skills that test a business before you launch it: a 3-lens board of directors (with an optional `/council` bridge), competitor scout, 100-buyer consumer panel powered by `run_workflow`, Van Westendorp pricing, offer architect, CFO unit economics, marketing director, brand designer, operations manager, launch lead, and a deterministic business plan compiler. Free, MIT, no signup, no API key.**

> **Thank you, Jake Schincariol!**
> This plugin was directly inspired by, and ported from, **Jake Schincariol's** [founder-skill](https://github.com/Jakeschincariol/founder-skill) ([opusjake.ai](https://opusjake.ai)). Thank you to Jake Schincariol for the original 11-skill pre-launch validation workflow, the three-lens board framework, the 100-buyer consumer panel design, and the zero-dependency deterministic Python tools.

`skills/founder-board` `skills/founder-competitors` `skills/founder-consumer` `skills/founder-pricing` `skills/founder-offer` `skills/founder-cfo` `skills/founder-marketing` `skills/founder-brand` `skills/founder-ops` `skills/founder-launch` `skills/founder-plan`

---

## Why This Port Exists: Solving Claude Code -> Antigravity Gotchas

Moving a multi-skill, multi-agent Claude Code plugin into Google Antigravity hits several subtle runtime and Windows incompatibilities. This plugin is engineered specifically for Antigravity:

| Porting Gotcha | Upstream Claude Code | Antigravity Founder Skill Solution |
| --- | --- | --- |
| **1. Plugin manifest & icon** | `.claude-plugin/plugin.json` with Claude-only fields | Native root `plugin.json` with valid Antigravity keys, 3 `suggestedPrompts`, and a 128x128 light/dark high-contrast `assets/logo.svg` |
| **2. Skill path resolution** | `${CLAUDE_SKILL_DIR}` (not expanded in Antigravity) | Runtime `<plugin-root>/skills/<skill>/...` path resolution plus automatic `<workspace>/founder/` (or scratch fallback when no workspace is open) |
| **3. Windows & PowerShell CLI** | `python3` and POSIX `< reply.txt` redirection | Cross-platform `python` invocation and PowerShell-safe piping (`Get-Content ... \| python ...`) |
| **4. 100-buyer panel friction** | 10 manual waves of 10 `Agent` calls + 100 file-write approvals + `panel.py check`/`save` retries | Native **`run_workflow`** engine (`skills/founder-consumer/run_panel.py`) with strict JSON Schema validation via `finish`, `flash_lite` model tiering, `with_budget()` caps, per-buyer error isolation, and immediate disk checkpointing |
| **5. Board orchestration** | `Agent` / `Task` (`subagent_type: general-purpose`) | Parallel `invoke_subagent` using custom `agents/founder-board-member.md`, plus an optional **`/founder-board --council`** bridge to [Antigravity Council](https://github.com/cognyv/antigravity-council) |
| **6. Native Antigravity tools** | Generic prose prompts and `$ARGUMENTS` | Wired to `ask_question` intake, `search_web` + `browser` subagent for competitor/ops research, `image-generator` for logo concepts, and optional `generative_ui` charts |

---

## Installation

### Option A: Global Plugin (Recommended, Available in Every Workspace)

**macOS / Linux:**
```bash
git clone https://github.com/cognyv/antigravity-founder-skill.git ~/.gemini/config/plugins/founder-skill
```

**Windows PowerShell:**
```powershell
git clone https://github.com/cognyv/antigravity-founder-skill.git "$env:USERPROFILE\.gemini\config\plugins\founder-skill"
```

### Option B: Workspace Plugin (Per-Project)

```bash
git clone https://github.com/cognyv/antigravity-founder-skill.git .agents/plugins/founder-skill
```

Requires **Python 3.8+** (`python` on `PATH`). Nothing to `pip install`.

---

## The Eleven Skills

Run them in order, or invoke any single skill on its own. Each skill reads what the earlier skills wrote in `founder/` inside your workspace:

```text
board -> competitors -> consumer -> pricing -> offer -> cfo -> marketing -> brand -> ops -> launch -> plan
```

| Command | Folder | Role | What It Does |
| --- | --- | --- | --- |
| `/founder-board` | `skills/founder-board` | Board of Directors | Three parallel subagents apply published frameworks (Offers from *$100M Offers*, Monopoly from *Zero to One*, Product from Isaacson's *Steve Jobs*), score the idea, name kill risks, and vote. Supports `--council` bridge. |
| `/founder-competitors` | `skills/founder-competitors` | Competitor Scout | Maps direct competitors, indirect alternatives, and substitutes from public sources with linked prices, positioning, and customer review complaints. |
| `/founder-consumer` | `skills/founder-consumer` | Consumer Panel | Spins up 100 simulated buyer agents (`--quick` for 20) via `run_workflow` with strict JSON Schema validation and tallies who buys, who passes, and why. |
| `/founder-pricing` | `skills/founder-pricing` | Pricing Strategist | Turns the panel's four price answers into a Van Westendorp acceptable price range, checks competitor pricing and CFO margins, and designs a price ladder. |
| `/founder-offer` | `skills/founder-offer` | Offer Architect | Builds a high-value, low-cost offer stack (bonuses, guarantee, real urgency, name) answering panel objections, then re-tests it on a quick panel. |
| `/founder-cfo` | `skills/founder-cfo` | CFO | Deterministic unit economics: contribution per unit, profit margin at plan, daily break-even, year-1 monthly ramp, cash needed, payback month, and what-ifs. |
| `/founder-marketing` | `skills/founder-marketing` | Marketing Director | Positioning backed by panel evidence, target channels, a dated 30-day launch campaign, ten hooks, budget split, and maximum allowable CAC. |
| `/founder-brand` | `skills/founder-brand` | Brand Designer | Ten name candidates with public trademark/domain/handle checks, voice and promise, colour/type/logo brief, and optional `image-generator` concepts. |
| `/founder-ops` | `skills/founder-ops` | Operations Manager | Daily operating cycle, real suppliers, weekly staffing rota, one-page SOPs, minimal tool stack, permit checklist, and risk register. |
| `/founder-launch` | `skills/founder-launch` | Launch Lead | Cheap real-world validation test first (pop-up, waitlist, or paid pilots), dated countdown, launch-day run sheet, and first 30-day metrics. |
| `/founder-plan` | `skills/founder-plan` | Business Planner | Compiles all outputs into `founder/business-plan.md` and `founder/one-pager.md` with a deterministic verdict computed by `compile.py`: `Profitable`, `Not yet`, or `Incomplete`. |

---

## Optional `/council` Bridge (`/founder-board --council`)

If you also have [Antigravity Council](https://github.com/cognyv/antigravity-council) installed (`~/.gemini/config/plugins/council`), you can upgrade the board meeting from the fast 3-lens pass to a full 3-round adversarial debate across 12 deeply grounded advisor brains:

```text
/founder-board --council --quick --workflow A specialty matcha cafe in Toronto selling $6.50 iced matcha lattes
```

`founder-board` initializes `founder/idea.md` and `founder/board/brief.md`, runs `/council` with your flags, and translates the Council's deterministic `verdict.md` and `verdict.json` (weighted score, Ruin Cap overrides, cruxes, minority dissent, and conditions) directly into `founder/board.md` so all downstream `founder-*` skills read it seamlessly. If `/council` is not installed, `founder-board` explains how to install it and offers to run the built-in 3-lens board instead.

---

## The 100-Buyer Consumer Panel (`run_workflow`)

By default, `/founder-consumer` uses Antigravity's **`run_workflow`** engine (`skills/founder-consumer/run_panel.py`):

- **Schema-enforced answers**: Every buyer agent returns structured JSON via `finish` validated against `BUYER_SCHEMA` (zero malformed JSON, zero 100-file approval prompts).
- **Cost & speed controls**: Runs buyer personas on `flash_lite` by default (`--model flash` for deeper reasoning) inside `with_budget()` token, agent, and wall-clock limits.
- **Wave checkpointing & fault isolation**: Runs waves of 10 buyers with per-buyer error handling so one failure never cancels a wave; every valid answer checkpoints immediately to `founder/panel/answers/<id>.json` and re-runs automatically resume only missing buyers.
- **Direct fallback (`--direct`)**: If you prefer manual `invoke_subagent` waves using `agents/founder-buyer.md`, pass `--direct`.

---

## Deterministic Python Tools & Tests

All four upstream tools are pure Python 3.8+ standard library with zero external dependencies and no network calls:

```powershell
python skills/founder-cfo/unit_economics.py founder/numbers.json --out founder/cfo.md
python skills/founder-consumer/panel.py init --customer founder/customer.json --pitch founder/pitch.md
python skills/founder-pricing/van_westendorp.py founder/panel/answers --price 6.50
python skills/founder-plan/compile.py --dir founder
```

Run the full unit test suite (including the `run_workflow` helper and Antigravity repo checks):

```powershell
python -m unittest discover -s tests -v
```

---

## Plugin Layout

```text
antigravity-founder-skill/
├── plugin.json                        # Antigravity plugin manifest
├── assets/logo.svg                    # 128x128 light/dark high-contrast plugin icon
├── agents/
│   ├── founder-board-member.md        # 3-lens board subagent
│   └── founder-buyer.md               # Direct-mode buyer persona subagent
├── skills/
│   ├── founder-board/                 # SKILL.md (with --council bridge), lenses.md
│   ├── founder-competitors/           # SKILL.md
│   ├── founder-consumer/              # SKILL.md, panel.py, run_panel.py, workflow_lib.py, examples
│   ├── founder-pricing/               # SKILL.md, van_westendorp.py
│   ├── founder-offer/                 # SKILL.md
│   ├── founder-cfo/                   # SKILL.md, unit_economics.py, example.json
│   ├── founder-marketing/             # SKILL.md
│   ├── founder-brand/                 # SKILL.md
│   ├── founder-ops/                   # SKILL.md
│   ├── founder-launch/                # SKILL.md
│   └── founder-plan/                  # SKILL.md, compile.py
└── tests/                             # Unit tests for all tools, workflow helpers, and plugin metadata
```

---

## Fine print

**The board applies published frameworks. It is not those people.** The three lenses are short summaries, in our own words, of ideas from *$100M Offers* by Alex Hormozi, *Zero to One* by Peter Thiel with Blake Masters, and Walter Isaacson's biography of Steve Jobs. The board never speaks as them, quotes them, or claims they endorse anything. This project is not affiliated with any of them.

**The consumer panel is simulated buyers, not customers.** It is a fast, cheap way to surface objections, segments, and wording before you spend. It is not a forecast: language models lean agreeable, so treat the buy rate as an upper bound and confirm the big calls with real people. `/founder-launch` starts with exactly that real-world test. Panel answers are research; never use them as testimonials.

**The numbers are only as good as the inputs.** The CFO marks every estimate as an estimate and asks for real quotes. Verify costs with suppliers and confirm structure, payroll, and tax with an accountant.

**Research uses public sources, with links.** No invented competitors, prices, reviews, or quotes. No scraping against a site's terms.

**Not financial, legal, or tax advice.** Permits, trademarks, and claims depend on where you operate. The skills tell you what to check and where; a qualified professional confirms it.

---

## License

Released under the [MIT License](LICENSE). Original `founder-skill` concept, skills, and deterministic Python tools by **Jake Schincariol** ([Jakeschincariol/founder-skill](https://github.com/Jakeschincariol/founder-skill), [opusjake.ai](https://opusjake.ai)); adapted and extended for Google Antigravity by **Cognyv**.
