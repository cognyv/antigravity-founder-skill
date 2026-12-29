#!/usr/bin/env python3
"""Antigravity Dynamic Workflow (run_workflow) engine for /founder-consumer.

Runs 20 to 100 simulated buyer agents with:
  - Strict JSON Schema enforcement on every buyer via finish (zero malformed JSON)
  - Model tiering (defaults to flash_lite for high fan-out efficiency)
  - Chunked waves with per-buyer error isolation (one failure never cancels a wave)
  - Immediate on-disk checkpointing into founder/panel/answers/<id>.json (resumable)
  - Hard token, agent, and wall-clock caps via with_budget()
  - Direct reuse of panel.py's state, validation, and deterministic tally logic
"""
from __future__ import annotations

import importlib.util
import json
import os
from pathlib import Path
from typing import Any


def _load_module(name: str, file_path: Path):
    spec = importlib.util.spec_from_file_location(name, str(file_path))
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Could not load module from {file_path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


plugin_root = Path(args["plugin_root"]).resolve()
panel_dir = str(Path(args["panel_dir"]).resolve())
buyer_model = str(args.get("buyer_model", "flash_lite"))
wave_size = max(1, int(args.get("wave_size", 10)))
max_retries = max(0, int(args.get("max_retries", 1)))

consumer_dir = plugin_root / "skills" / "founder-consumer"
panel_mod = _load_module("founder_panel_runtime", consumer_dir / "panel.py")
wf_lib = _load_module("founder_workflow_lib", consumer_dir / "workflow_lib.py")

state_preview, cards_preview = panel_mod.load_state(panel_dir)
total_cards = len(cards_preview)

max_tokens = int(args.get("max_tokens", 1_000_000 if total_cards <= 25 else 4_000_000))
max_seconds = int(args.get("max_seconds", 300 if total_cards <= 25 else 900))
max_agents = int(args.get("max_agents", total_cards + max(10, total_cards // 4)))


async def run_panel_workflow(scope) -> dict[str, Any]:
    state, cards = panel_mod.load_state(panel_dir)
    target = state["customer"]["target"]
    pitch = state["pitch"]

    def get_pending() -> list[dict[str, Any]]:
        pending = []
        for card in cards:
            out_path = panel_mod._path(panel_dir, "answers", card["id"] + ".json")
            if panel_mod._answer_ok(out_path, card["id"]) is not None:
                pending.append(card)
        return pending

    async def run_one_buyer(card: dict[str, Any]) -> dict[str, Any]:
        ans_path = panel_mod._path(panel_dir, "answers", card["id"] + ".json")
        try:
            raw = await agent(
                prompt=wf_lib.build_buyer_prompt(card, pitch, target),
                schema=wf_lib.BUYER_SCHEMA,
                role=f"Buyer {card['id']} ({card['name']})",
                type_name="self",
                model=buyer_model,
            )
            cleaned = wf_lib.normalize_buyer_answer(raw, card["id"])
            panel_mod._write_json(ans_path, cleaned)
            prob = panel_mod._answer_ok(ans_path, card["id"])
            if prob is not None:
                if os.path.exists(ans_path):
                    os.remove(ans_path)
                return {"id": card["id"], "ok": False, "error": prob}
            return {"id": card["id"], "ok": True, "buys": bool(cleaned["buys"])}
        except BudgetExceeded:
            raise
        except Exception as exc:
            return {"id": card["id"], "ok": False, "error": str(exc)}

    for attempt in range(max_retries + 1):
        pending = get_pending()
        if not pending:
            break
        label = "Initial Pass" if attempt == 0 else f"Retry Pass {attempt}"
        waves = wf_lib.chunk_items(pending, wave_size)
        log(f"{label}: {len(pending)} buyer(s) in {len(waves)} wave(s) of up to {wave_size} using model={buyer_model}.")
        for wave_idx, chunk in enumerate(waves, 1):
            phase(f"{label} - Wave {wave_idx}/{len(waves)} ({len(chunk)} buyers)")
            outcomes = await parallel(chunk, run_one_buyer)
            ok_count = sum(1 for item in outcomes if item["ok"])
            fail_items = [item for item in outcomes if not item["ok"]]
            log(f"Wave {wave_idx}/{len(waves)} finished: {ok_count}/{len(chunk)} valid.")
            for fail in fail_items:
                log(f"  {fail['id']} failed: {fail['error']}")

    phase("Tally Results")
    res = panel_mod.tally(panel_dir)
    md_text = panel_mod.results_md(res)
    results_md_path = panel_mod._path(panel_dir, "results.md")
    results_json_path = panel_mod._path(panel_dir, "results.json")
    with open(results_md_path, "w", encoding="utf-8") as fh:
        fh.write(md_text)
    panel_mod._write_json(results_json_path, res)

    usage = tokens_used(scope)
    log(
        f"Tally complete: {res['buys']} buy / {res['passes']} pass "
        f"({res['buy_rate'] * 100:.0f}%), {res['answered']}/{res['dealt']} answered. "
        f"Total tokens: {usage['total_tokens']:,}"
    )
    return {
        "business": res["business"],
        "buys": res["buys"],
        "passes": res["passes"],
        "buy_rate": res["buy_rate"],
        "answered": res["answered"],
        "dealt": res["dealt"],
        "skipped": res["skipped"],
        "results_md": results_md_path,
        "results_json": results_json_path,
        "tokens_used": usage,
    }


try:
    result = await with_budget(
        run_panel_workflow,
        max_tokens=max_tokens,
        max_agents=max_agents,
        max_seconds=max_seconds,
    )
    print(json.dumps(result, indent=2))
except BudgetExceeded as exc:
    log(f"Consumer panel workflow stopped by budget cap: {exc}")
    raise
