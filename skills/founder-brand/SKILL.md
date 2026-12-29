---
name: founder-brand
description: >-
  Your brand designer. Names the business (with trademark, domain, and handle
  checks to run before falling in love with a name), writes the voice, a
  one-line promise, and a tagline, and briefs the look: colours, type, logo
  concepts (using Antigravity's built-in image-generator when requested), and
  the first things a customer sees so they match the positioning the marketing
  director chose. Use when the user says "name my business", "brand this",
  "logo", "brand identity", "what should it look like", "tagline", or "brand
  voice".
---

# founder-brand

A brand is the promise a customer remembers. This skill makes it specific to the
positioning the pack already found, not a mood board of nice colours.

Apply this skill to any name ideas or brand constraints the user shared, or read
from `<founder-dir>/`.

## Paths & Output Directory

- Output directory (`<founder-dir>`):
  - If a workspace is open, use `<workspace>/founder/`.
  - If no workspace is open, use `~/.gemini/antigravity/scratch/<business-slug>/founder/`.

## Step 1: read the brief

`<founder-dir>/idea.md`, `<founder-dir>/marketing.md` (the positioning line and
the first audience), `<founder-dir>/competitors.md` (names and looks to stay
clear of), and the panel's reasons buyers buy (`<founder-dir>/panel/results.md`).
If the positioning is missing, ask for it or run `/founder-marketing` first.

## Step 2: name candidates

Ten candidates across different styles (descriptive, evocative, invented, the
founder's name, a place). For each: what it says, how it sounds out loud, how it
reads on a sign or an app icon, and the risk. Then shortlist three and run
public checks via `search_web` so the user knows what to verify next:

- **Trademark**: search the official register for each market (USPTO in the US,
  CIPO in Canada, EUIPO in the EU, UKIPO in the UK) for the name in the same
  class of goods and services. Give the search links and the classes to check.
- **Domain**: check whether the `.com` and local domain appear taken or
  available (check, do not assume); list good alternatives if taken.
- **Handles**: Instagram, TikTok, X, YouTube.
- **Confusion**: no name close to a competitor in `<founder-dir>/competitors.md`.

Say plainly that you can only run public searches, a trademark lawyer confirms
it, and nothing is registered until the user registers it.

## Step 3: voice and promise

- The one-line promise (what the customer can count on, every time).
- A tagline, three options.
- The voice in three adjectives, each with a do and a don't, and a before/after
  rewrite of one line from `<founder-dir>/pitch.md`.

## Step 4: the look, as a brief

- **Colour**: 2 to 3 core colours with hex values and the job of each, plus the
  contrast check for text on each (WCAG AA at least).
- **Type**: one display and one text face, free or licensed, with where to get
  them. No font the user does not have a licence for.
- **Logo brief**: what it must say, where it must work (a sign, a cup, a 32px
  app icon), what to avoid. Offer to generate visual logo concepts with
  Antigravity's built-in `image-generator` subagent (and mention the `brand-kit`
  skill if installed for a full 5-panel style guide board); clearly mark any
  generated concepts as concepts, not a finished trademarked logo.
- **The first five touchpoints**: the sign or homepage, the packaging, the
  receipt or confirmation, the first social post, the reply to the first
  complaint.

## Rules

- Never copy a competitor's name, logo, colours, or tagline.
- No fonts, images, or icons the user has no right to use.
- Not legal advice on trademarks.

## Output

`<founder-dir>/brand.md`. Next: `/founder-ops` and `/founder-launch`.
