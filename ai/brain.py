from __future__ import annotations

import logging
import os
import random
from concurrent.futures import Future, ThreadPoolExecutor

from ai.prompts import SYSTEM_PROMPT, build_prompt
from ai.state import serialize_board
from combat.actions import Action
from units.base import Unit

logger = logging.getLogger(__name__)


class Brain:
    """AI decision maker. Uses a local LLM if available, falls back to random."""

    def __init__(self, config: dict) -> None:
        self.config = config
        self._model = None
        self._executor = ThreadPoolExecutor(max_workers=1)
        self._pending: dict[int, Future[int]] = {}
        self._load_model()

    def _load_model(self) -> None:
        model_path = self.config.get("model_path", "")
        if not os.path.exists(model_path):
            logger.warning("Model not found at %s — using random fallback", model_path)
            return
        try:
            from llama_cpp import Llama

            self._model = Llama(
                model_path=model_path,
                n_ctx=512,
                n_threads=4,
                verbose=False,
            )
            logger.info("Model loaded: %s", model_path)
        except ImportError:
            logger.warning("llama-cpp-python not installed — using random fallback")
        except Exception as e:
            logger.warning("Failed to load model: %s — using random fallback", e)

    @property
    def has_model(self) -> bool:
        return self._model is not None

    def request_decision(self, unit: Unit, actions: list[Action], all_units: list[Unit]) -> None:
        """Submit an async decision request for a unit."""
        if unit.unit_id in self._pending:
            return

        if not self.has_model:
            # Random fallback — instant
            result = random.randint(0, len(actions) - 1)
            future: Future[int] = Future()
            future.set_result(result)
            self._pending[unit.unit_id] = future
            return

        board_state = serialize_board(unit, all_units)
        prompt = build_prompt(board_state, actions)
        num_actions = len(actions)
        self._pending[unit.unit_id] = self._executor.submit(self._infer, prompt, num_actions)

    def get_decision(self, unit_id: int) -> int | None:
        """Return decision index if ready, None if still pending."""
        future = self._pending.get(unit_id)
        if future is None:
            return None
        if not future.done():
            return None
        del self._pending[unit_id]
        try:
            return future.result()
        except Exception:
            return 0

    def has_pending(self, unit_id: int) -> bool:
        return unit_id in self._pending

    def _infer(self, prompt: str, num_actions: int) -> int:
        result = self._model(
            prompt,
            max_tokens=self.config.get("max_tokens", 20),
            temperature=self.config.get("temperature", 0.7),
        )
        text = result["choices"][0]["text"].strip()
        return self._parse_action(text, num_actions)

    @staticmethod
    def _parse_action(text: str, num_actions: int) -> int:
        """Extract action number from model output."""
        for char in text:
            if char.isdigit():
                idx = int(char) - 1  # 1-indexed → 0-indexed
                return max(0, min(idx, num_actions - 1))
        return 0

    def shutdown(self) -> None:
        self._executor.shutdown(wait=False)
