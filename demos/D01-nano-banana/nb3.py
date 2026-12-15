#!/usr/bin/env python3
"""D01 — Nano Banana 3 stage runner (skeleton).

Model pinned: gemini-nano-banana-3, Google AI Studio, API v1beta.
Rules from review (issue #1):
  - log usage per operation to outputs/usage-log.jsonl (cost, images, tokens)
  - layers: base opaque, foreground clean alpha, billed per returned layer
  - views: one call per view FROM THE MASTER, <=2 retries, rejects kept
  - 300s+ client timeouts (high-thinking calls take minutes)
  - no temperature/topP/seed: tune thinking_level + image_size only

Request/response shapes are TODO against the live v1beta docs — this
skeleton deliberately fails loudly rather than guessing a payload.
"""
import json
import os
import sys
import time
from pathlib import Path

MODEL = "gemini-nano-banana-3"
API_ROOT = "https://generativelanguage.googleapis.com/v1beta"
OUT = Path(__file__).parent / "outputs"
USAGE_LOG = OUT / "usage-log.jsonl"
TIMEOUT_S = 300

STAGES = {
    # stage: (prompt source, kind, notes)
    "env-master": ("../_benchmark/prompts/ENV-1-field-station.md", "image", "2K high"),
    "env-layers": ("../_benchmark/prompts/ENV-1-field-station.md", "layers", "split from approved master"),
    "env-depth": ("../_benchmark/prompts/ENV-1-field-station.md", "image", "depth encoding — decode before use"),
    "env-normals": ("../_benchmark/prompts/ENV-1-field-station.md", "image", "tangent-space normals"),
    "chr-master": ("../_benchmark/prompts/CHR-1-field-surveyor.md", "image", "2K high"),
    "chr-views": ("../_benchmark/prompts/CHR-1-field-surveyor.md", "views", "4 views + <=2 retries each"),
    "prop1": ("../_benchmark/prompts/PROP-1-theodolite.md", "image", "D02 frozen baseline"),
}


def log_usage(stage: str, **kwargs) -> None:
    USAGE_LOG.parent.mkdir(parents=True, exist_ok=True)
    row = {"stage": stage, "model": MODEL, "seconds": round(time.time() - _t0, 1),
           "date": time.strftime("%Y-%m-%dT%H:%M:%S%z"), **kwargs}
    with USAGE_LOG.open("a") as f:
        f.write(json.dumps(row) + "\n")
    print(json.dumps(row))


def generate(stage: str, prompt: str, kind: str, notes: str) -> None:
    raise NotImplementedError(
        "NB3 v1beta request/response shape not pinned yet — wire this against "
        "https://aistudio.google.com/docs/image-generation before first run. "
        f"(stage={stage}, kind={kind}, notes={notes})"
    )
    # expected shape, to be corrected against live docs:
    #   POST {API_ROOT}/models/{MODEL}:generateContent?key=GOOGLE_API_KEY
    #   body: contents[{parts:[{text: prompt}]}], generationConfig{imageConfig...}
    #   response: inlineData parts (image/png) -> save under outputs/
    #   then: log_usage(stage, images_returned=n, cost_usd=..., tokens=...)


def main() -> None:
    stage = sys.argv[1] if len(sys.argv) > 1 else ""
    if stage not in STAGES:
        sys.exit(f"unknown stage {stage!r}; one of: {', '.join(STAGES)}")
    if not os.environ.get("GOOGLE_API_KEY"):
        sys.exit("GOOGLE_API_KEY not set")
    global _t0
    _t0 = time.time()
    prompt_file, kind, notes = STAGES[stage]
    prompt = (Path(__file__).parent / prompt_file).read_text()
    generate(stage, prompt, kind, notes)


if __name__ == "__main__":
    main()
