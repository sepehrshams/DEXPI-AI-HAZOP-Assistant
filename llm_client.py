"""
Dual-Mode LLM Client for DEXPI-Assisted Process Hazard Analysis (PHA).

Supports any OpenAI-compatible endpoint (OpenAI, Gemini OpenAI-compat, OpenRouter,
local Ollama/vLLM) when an API key or local base URL is provided, and signals
clean fallback to the deterministic DEXPI graph reasoning engine when offline.
"""

from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass
from typing import Any


@dataclass
class LLMConfig:
    mode: str = "auto"  # "auto" | "live" | "offline"
    api_key: str = ""
    base_url: str = ""
    model: str = "gpt-4o-mini"
    language: str = "fa"  # "fa" (Persian+English tech terms) or "en"

    def is_live_enabled(self) -> bool:
        if self.mode == "offline":
            return False
        key = self.api_key or os.getenv("OPENAI_API_KEY", "")
        base = self.base_url or os.getenv("OPENAI_BASE_URL", "")
        if key:
            return True
        # Local Ollama/vLLM often works with a dummy key when base_url is set
        if base and ("localhost" in base or "127.0.0.1" in base):
            return True
        return False


def call_llm_json(system_prompt: str, user_payload: dict[str, Any], cfg: LLMConfig) -> tuple[dict[str, Any] | None, str]:
    """
    Invoke an OpenAI-compatible LLM expecting strict JSON back.
    Returns (parsed_json_or_None, status_note).
    """
    if not cfg.is_live_enabled():
        return None, "offline_dexpi_graph_engine"

    try:
        from openai import OpenAI

        api_key = cfg.api_key or os.getenv("OPENAI_API_KEY") or "ollama"
        base_url = cfg.base_url or os.getenv("OPENAI_BASE_URL") or None
        model = cfg.model or os.getenv("OPENAI_MODEL") or "gpt-4o-mini"

        client = OpenAI(api_key=api_key, base_url=base_url, timeout=45.0)
        resp = client.chat.completions.create(
            model=model,
            temperature=0.2,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": json.dumps(user_payload, ensure_ascii=False, indent=2)},
            ],
        )
        text = resp.choices[0].message.content or ""
        parsed = _extract_json_block(text)
        if parsed is not None:
            return parsed, f"live_llm:{model}"
        return None, f"llm_parse_fallback:{model}"
    except Exception as exc:
        return None, f"llm_error_fallback:{type(exc).__name__}: {exc}"


def _extract_json_block(text: str) -> dict[str, Any] | None:
    text = text.strip()
    try:
        return json.loads(text)
    except Exception:
        pass
    match = re.search(r"```(?:json)?\s*(\{.*\})\s*```", text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(1))
        except Exception:
            pass
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end > start:
        try:
            return json.loads(text[start : end + 1])
        except Exception:
            pass
    return None
