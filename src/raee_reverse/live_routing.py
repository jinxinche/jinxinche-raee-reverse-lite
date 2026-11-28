"""Live five-policy comparison support: oracles, an OpenAI-style transport, profiles.

The API key is read from the environment by the caller and handed to
ChatTransport. It is never stored on a record. Every string that leaves this
module for a record goes through ``redact``. Missing usage stays unknown.
"""

from __future__ import annotations

import json
import re
import threading
import time
import zlib
from decimal import Decimal
from pathlib import Path
from typing import Any, Callable

_THINK = re.compile(r"<think>.*?</think>", re.DOTALL)
_FENCE = re.compile(r"^```[a-zA-Z]*\s*|\s*```$")


def redact(text: Any, secrets: list[str]) -> str:
    out = str(text)
    for secret in secrets:
        if secret:
            out = out.replace(secret, "[REDACTED]")
    return out


# ---------------------------------------------------------------- oracles
def _to_int(text: str, base: int) -> int | None:
    value = text.strip().lower().replace(",", "").replace("_", "").replace(" ", "")
    if value.startswith("0x"):
        value, base = value[2:], 16
    try:
        return int(value, base)
    except ValueError:
        return None


def _hex_bytes(text: str) -> bytes | None:
    value = text.strip().lower().replace("0x", "").replace(" ", "")
    if not value or len(value) % 2 or not re.fullmatch(r"[0-9a-f]+", value):
        return None
    return bytes.fromhex(value)


def make_oracle(spec: dict[str, Any]) -> Callable[[str], bool]:
    """Deterministic independent check. The model answer is never the ground truth."""
    kind = spec["kind"]

    if kind == "int":
        want, base = int(spec["value"]), int(spec.get("base", 10))
        return lambda answer: _to_int(answer, base) == want

    if kind == "set":
        want = sorted(str(item).upper() for item in spec["value"])

        def check_set(answer: str) -> bool:
            got = sorted({part.strip().upper() for part in re.split(r"[,\s]+", answer) if part.strip()})
            return got == want

        return check_set

    if kind == "adler_high_lt_low":
        def check(answer: str) -> bool:
            data = _hex_bytes(answer)
            if not data or len(data) > 100000:
                return False
            value = zlib.adler32(data)
            return (value >> 16) < (value & 0xFFFF)

        return check

    if kind == "adler_collision3":
        def check(answer: str) -> bool:
            parts = [p.strip() for p in answer.split(",")]
            if len(parts) != 2:
                return False
            a, b = _hex_bytes(parts[0]), _hex_bytes(parts[1])
            return bool(a and b and len(a) == 3 and len(b) == 3 and a != b and zlib.adler32(a) == zlib.adler32(b))

        return check

    if kind == "adler_sum1_zero":
        limit = int(spec.get("max_bytes", 300))

        def check(answer: str) -> bool:
            data = _hex_bytes(answer)
            return bool(data and len(data) <= limit and (zlib.adler32(data) & 0xFFFF) == 0)

        return check

    if kind == "crc_nonlinear":
        def check(answer: str) -> bool:
            parts = [p.strip() for p in answer.split(",")]
            if len(parts) != 2:
                return False
            a, b = _hex_bytes(parts[0]), _hex_bytes(parts[1])
            if not a or not b or len(a) != len(b):
                return False
            x = bytes(i ^ j for i, j in zip(a, b))
            return zlib.crc32(x) != (zlib.crc32(a) ^ zlib.crc32(b))

        return check

    raise ValueError(f"unknown oracle kind {kind}")


def load_tasks(path: str | Path) -> list[dict[str, Any]]:
    """Build harness tasks. ``prompt`` is the raw prompt; ``context`` feeds context compression."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    tasks = []
    for item in data["tasks"]:
        task = dict(item)
        task["prompt"] = item["raw_prompt"]
        task["oracle"] = make_oracle(item["oracle"])
        tasks.append(task)
    return tasks


# ---------------------------------------------------------------- profiles
def load_live_profiles(profile_path: str | Path, price_path: str | Path) -> list[dict[str, Any]]:
    """Profiles with the price table attached, including a cache-read price as the other-token price."""
    profiles = json.loads(Path(profile_path).read_text(encoding="utf-8"))["profiles"]
    prices = json.loads(Path(price_path).read_text(encoding="utf-8"))
    loaded = []
    for profile in profiles:
        item = dict(profile)
        entry = (prices.get("prices") or {}).get(item.get("price_id"))
        if isinstance(entry, dict) and "input_per_million" in entry and "output_per_million" in entry:
            price = {
                "input_per_million": str(entry["input_per_million"]),
                "output_per_million": str(entry["output_per_million"]),
                "currency": prices.get("currency"),
                "observed_at": prices.get("observed_at"),
            }
            if "cache_read_per_million" in entry:
                price["other_per_million"] = str(entry["cache_read_per_million"])
            item["price_status"] = "known"
            item["price"] = price
        else:
            item["price_status"] = "unknown"
            item["price"] = None
        item["capability_verified"] = False
        loaded.append(item)
    return loaded


# ---------------------------------------------------------------- transport
def clean_text(raw: str) -> str:
    """Strip <think> blocks and code fences; return the JSON object text when one is present.

    A non-string "answer" value is converted to its JSON text so the harness
    parser (which needs a string) sees it. This changes format, not content.
    """
    text = _THINK.sub("", raw or "").strip()
    text = _FENCE.sub("", text).strip()
    start, end = text.find("{"), text.rfind("}")
    if start != -1 and end > start:
        candidate = text[start : end + 1]
        try:
            parsed = json.loads(candidate)
        except json.JSONDecodeError:
            return text
        if isinstance(parsed, dict):
            if "answer" in parsed and not isinstance(parsed["answer"], str):
                parsed["answer"] = json.dumps(parsed["answer"])
            return json.dumps(parsed)
    return text


class SpendGuard:
    """Stop issuing calls once the running list-price estimate or the deadline is reached."""

    def __init__(self, cap: Decimal, deadline_epoch: float | None = None) -> None:
        self.cap = cap
        self.deadline = deadline_epoch
        self.spent = Decimal(0)
        self.lock = threading.Lock()
        self.tripped: str | None = None

    def add(self, amount: Decimal) -> None:
        with self.lock:
            self.spent += amount

    def check(self) -> str | None:
        with self.lock:
            if self.tripped:
                return self.tripped
            if self.spent >= self.cap:
                self.tripped = f"spend cap reached ({self.spent} >= {self.cap})"
            elif self.deadline is not None and time.time() >= self.deadline:
                self.tripped = "wall-clock deadline reached"
            return self.tripped


class ChatTransport:
    """OpenAI-style /chat/completions over HTTPS with per-request timeout and bounded retry."""

    live = True

    def __init__(
        self,
        *,
        endpoint: str,
        api_key: str,
        session: Any,
        guard: SpendGuard,
        max_completion_tokens: int = 6000,
        connect_timeout: float = 10.0,
        read_timeout: float = 150.0,
        retries: int = 3,
        backoff: float = 2.0,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        self.endpoint = endpoint
        self._key = api_key
        self.session = session
        self.guard = guard
        self.max_completion_tokens = max_completion_tokens
        self.timeout = (connect_timeout, read_timeout)
        self.retries = retries
        self.backoff = backoff
        self.sleep = sleep
        self.log: list[dict[str, Any]] = []
        self._log_lock = threading.Lock()

    def _record(self, entry: dict[str, Any]) -> None:
        with self._log_lock:
            self.log.append(entry)

    def call(self, *, profile: dict[str, Any], prompt: str, task_id: str | None) -> dict[str, Any]:
        started = time.perf_counter()
        attempts: list[str] = []
        for attempt in range(self.retries + 1):
            tripped = self.guard.check()
            if tripped:
                raise RuntimeError(f"aborted before request: {tripped}")
            error = None
            try:
                response = self.session.post(
                    self.endpoint,
                    headers={"Authorization": f"Bearer {self._key}", "Content-Type": "application/json"},
                    json={
                        "model": profile["model"],
                        "messages": [{"role": "user", "content": prompt}],
                        "max_completion_tokens": self.max_completion_tokens,
                    },
                    timeout=self.timeout,
                )
            except Exception as exc:  # timeouts and connection errors
                error = f"{type(exc).__name__}"
                response = None
            if response is not None:
                if response.status_code == 200:
                    try:
                        body = response.json()
                    except ValueError:
                        body = None
                    if isinstance(body, dict) and body.get("choices"):
                        return self._finish(profile, body, started, attempts, task_id)
                    base = (body or {}).get("base_resp") if isinstance(body, dict) else None
                    error = f"HTTP 200 without choices (base_resp={json.dumps(base)[:200]})"
                else:
                    error = f"HTTP {response.status_code}: {redact(response.text[:200], [self._key])}"
                    if response.status_code in (400, 401, 403, 404):
                        attempts.append(error)
                        raise RuntimeError("; ".join(attempts))
            attempts.append(redact(error, [self._key]))
            if attempt < self.retries:
                self.sleep(self.backoff * (2**attempt))
        raise RuntimeError("; ".join(attempts))

    def _finish(self, profile: dict[str, Any], body: dict[str, Any], started: float, attempts: list[str], task_id: str | None) -> dict[str, Any]:
        choice = body["choices"][0]
        message = choice.get("message") or {}
        usage = body.get("usage") or {}
        prompt_tokens = usage.get("prompt_tokens")
        completion_tokens = usage.get("completion_tokens")
        cached = ((usage.get("prompt_tokens_details") or {}).get("cached_tokens"))
        if prompt_tokens is not None and cached is None:
            cached = 0
        input_tokens = None if prompt_tokens is None else int(prompt_tokens) - int(cached or 0)
        other = None if cached is None else int(cached)
        result = {
            "text": clean_text(message.get("content") or ""),
            "input_tokens": input_tokens,
            "output_tokens": None if completion_tokens is None else int(completion_tokens),
            "other_billed_tokens": other,
            "latency_seconds": time.perf_counter() - started,
            "cancelled": False,
            "retries": len(attempts),
            "retry_errors": list(attempts),
            "finish_reason": choice.get("finish_reason"),
            "reasoning_tokens": (usage.get("completion_tokens_details") or {}).get("reasoning_tokens"),
            "request_id": body.get("id"),
        }
        price = profile.get("price") if profile.get("price_status") == "known" else None
        if price and None not in (input_tokens, other, completion_tokens):
            amount = (
                Decimal(input_tokens) * Decimal(price["input_per_million"])
                + Decimal(int(completion_tokens)) * Decimal(price["output_per_million"])
                + Decimal(other) * Decimal(price.get("other_per_million", "0"))
            ) / Decimal(1_000_000)
            self.guard.add(amount)
        self._record({
            "task_id": task_id,
            "model": profile["model"],
            "retries": len(attempts),
            "retry_errors": list(attempts),
            "finish_reason": result["finish_reason"],
            "reasoning_tokens": result["reasoning_tokens"],
            "request_id": result["request_id"],
            "prompt_tokens_total": None if prompt_tokens is None else int(prompt_tokens),
            "cached_tokens": other,
        })
        return result
