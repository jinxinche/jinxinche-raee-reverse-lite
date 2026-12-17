"""Live five-policy comparison support: oracles, an OpenAI-style transport, profiles.

The API key is read from the environment by the caller and handed to
ChatTransport. It is never stored on a record. Every string that leaves this
module for a record goes through ``redact``. Missing usage stays unknown.
"""

from __future__ import annotations

import argparse
import hashlib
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

    if kind == "text":
        want = str(spec["value"])

        def check_text(answer: str) -> bool:
            return answer.strip() == want

        return check_text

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


DEFAULT_CONNECT_TIMEOUT = 10.0
DEFAULT_READ_TIMEOUT = 150.0
DEFAULT_RETRIES = 3
CLOSED_OUTPUT_TOKENS = 6000
FALLBACK_TIERS = ("T1", "T2", "T3")


class TransportFailure(RuntimeError):
    """A call that never returned choices. ``failed_attempts`` are not billed here."""

    def __init__(self, message: str, failed_attempts: list[dict[str, Any]]) -> None:
        super().__init__(message)
        self.failed_attempts = failed_attempts


def scaled_read_timeout(max_completion_tokens: int) -> float:
    """Scale the closed 150s read timeout by the output cap over 6000.

    16000 tokens is 400 seconds. This is not applied unless a run asks for
    ``scale``. A labeled re-run that uses it needs a new frozen goal.
    """
    if max_completion_tokens < 1:
        raise ValueError("max_completion_tokens must be >= 1")
    return DEFAULT_READ_TIMEOUT * max_completion_tokens / CLOSED_OUTPUT_TOKENS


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
        self.failed_attempts: list[dict[str, Any]] = []
        self._log_lock = threading.Lock()

    def _record(self, entry: dict[str, Any]) -> None:
        with self._log_lock:
            self.log.append(entry)

    def _note_failure(self, profile: dict[str, Any], task_id: str | None, error_class: str, elapsed: float, records: list[dict[str, Any]]) -> None:
        entry = {
            "task_id": task_id,
            "model": profile.get("model"),
            "attempt": len(records) + 1,
            "error_class": error_class,
            "elapsed_seconds": elapsed,
            "cost_status": "unknown",
            "input_tokens": None,
            "output_tokens": None,
            "other_billed_tokens": None,
        }
        records.append(entry)
        with self._log_lock:
            self.failed_attempts.append(entry)

    def _give_up(self, message: str, records: list[dict[str, Any]]) -> None:
        raise TransportFailure(message, list(records))

    def call(self, *, profile: dict[str, Any], prompt: str, task_id: str | None) -> dict[str, Any]:
        started = time.perf_counter()
        attempts: list[str] = []
        records: list[dict[str, Any]] = []
        for attempt in range(self.retries + 1):
            tripped = self.guard.check()
            if tripped:
                self._give_up(f"aborted before request: {tripped}", records)
            error = None
            error_class = "unknown"
            attempt_started = time.perf_counter()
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
                error_class = type(exc).__name__
                error = error_class
                response = None
            elapsed = time.perf_counter() - attempt_started
            if response is not None:
                if response.status_code == 200:
                    try:
                        body = response.json()
                    except ValueError:
                        body = None
                    if isinstance(body, dict) and body.get("choices"):
                        return self._finish(profile, body, started, attempts, task_id)
                    base = (body or {}).get("base_resp") if isinstance(body, dict) else None
                    error_class = "HTTP 200 without choices"
                    error = f"HTTP 200 without choices (base_resp={json.dumps(base)[:200]})"
                else:
                    error_class = f"HTTP {response.status_code}"
                    error = f"HTTP {response.status_code}: {redact(response.text[:200], [self._key])}"
                    if response.status_code in (400, 401, 403, 404):
                        attempts.append(error)
                        self._note_failure(profile, task_id, error_class, elapsed, records)
                        self._give_up("; ".join(attempts), records)
            self._note_failure(profile, task_id, error_class, elapsed, records)
            attempts.append(redact(error, [self._key]))
            if attempt < self.retries:
                self.sleep(self.backoff * (2**attempt))
        self._give_up("; ".join(attempts), records)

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


# ---------------------------------------------------------------- variants
# Frozen follow-ups. The closed 2026-11-28 files are not inputs to be rewritten.
CLOSED_TASKS_REL = "docs/a18/live/tasks_2026-11-28.json"
CLOSED_SPEC_REL = "docs/a18/live/SPEC.md"
CLOSED_TASKS_SHA256 = "abf67c5ae9fbe764495bc447744d7cfd3382fcae0287594028bc528a0dd9fed7"
VARIANT_CATALOG_REL = "docs/a18/live/variants_2026-12-04.json"
VARIANT_SPEC_REL = "docs/a18/live/SPEC_VARIANTS_2026-12-04.md"
LIVE_ENDPOINT = "https://api.minimaxi.com/v1/chat/completions"
LIVE_TIER_MAP = {"T1": "MiniMax-M3.1-Flash", "T3": "MiniMax-M3"}
LARGER_CAP_TOKENS = 16000
DOCUMENTED_RECOMMENDED_TOKENS = 131072
DOCUMENTED_MAXIMUM_TOKENS = 524288
OUTPUT_CAP_SOURCE_URL = "https://platform.minimaxi.com/docs/api-reference/text/api/openapi-chat-openai.json"
OUTPUT_CAP_SOURCE_SHA256 = "12ab0a22c032883da608b3d37aa8bfb0665e888d44946c884bdfac0badb216c5"
LENGTH_SUBSET = (
    "explain-adler-ff-5553",
    "counter-adler-halves",
    "counter-adler-sum1-zero",
    "counter-crc-linearity",
)
VARIANT_IDS = ("larger-cap-zlib", "repeats-length-subset", "lua-base64-tasks")
PER_VARIANT_SPEND = {
    "larger-cap-zlib": Decimal("12"),
    "repeats-length-subset": Decimal("4"),
    "lua-base64-tasks": Decimal("4"),
}
CLOSED_FILE_SHA256 = {
    "docs/a18/live/SPEC.md": "40f222b729f487dd1b1432a86d66cf93484bf3e46cae61306660a4cd6af9411e",
    "docs/a18/live/tasks_2026-11-28.json": CLOSED_TASKS_SHA256,
    "docs/a18/live/ROUTING_LIVE_2026-11-28.md": "f98d4f2fa37e64d584759a6760079fbdac0db00117372e4f762c237104c53b1b",
    "docs/a18/live/routing_live_minimax_cn_2026-11-28.json": "93520f90834d8070c7beb564373b78397851224c19c6c8b34e2e2d2c6cad4b96",
    "src/raee_reverse/path_guard.py": "ae51de0c68fd766ae739faf992e456f02d59855a61193862e49ff2e38e4a4c64",
}
FROZEN_POLICIES = (
    "fixed_high_tier",
    "fixed_economy",
    "fixed_by_task_type",
    "auto_difficulty_routing",
    "auto_routing_plus_context_optimization",
)
MEASUREMENT_FLAGS = (
    "--max-completion-tokens",
    "--tasks",
    "--repeats",
    "--task-ids",
    "--spend-cap-cny",
    "--deadline-minutes",
    "--limit-tasks",
    "--connect-timeout",
    "--read-timeout",
    "--retries",
    "--missing-tier-fallback",
    "--length-as-unfinished",
    "--record-run-diagnostics",
)
FROZEN_VARIANT_LOCK = ("connect_timeout", "read_timeout", "retries", "missing_tier_fallback", "length_as_unfinished")


class RunPlan:
    """Resolved settings for one invocation. A labeled variant ignores extra flags."""

    def __init__(
        self,
        *,
        variant_id: str | None,
        tasks_file: Path,
        tasks_file_rel: str,
        task_ids: tuple[str, ...] | None,
        repeats: int,
        max_completion_tokens: int,
        spend_cap_cny: str,
        deadline_minutes: float,
        limit_tasks: int,
        spec: str | None,
        endpoint: str,
        tier_map: dict[str, str],
        output: str,
        key_env: str,
        dry_run: bool,
        closed_default: bool,
        connect_timeout: float = DEFAULT_CONNECT_TIMEOUT,
        read_timeout: float = DEFAULT_READ_TIMEOUT,
        read_timeout_mode: str = "default",
        retries: int = DEFAULT_RETRIES,
        missing_tier_fallback: str | None = None,
        length_as_unfinished: bool = False,
        record_run_diagnostics: bool = False,
    ) -> None:
        self.variant_id = variant_id
        self.tasks_file = tasks_file
        self.tasks_file_rel = tasks_file_rel
        self.task_ids = task_ids
        self.repeats = repeats
        self.max_completion_tokens = max_completion_tokens
        self.spend_cap_cny = spend_cap_cny
        self.deadline_minutes = deadline_minutes
        self.limit_tasks = limit_tasks
        self.spec = spec
        self.endpoint = endpoint
        self.tier_map = tier_map
        self.output = output
        self.key_env = key_env
        self.dry_run = dry_run
        self.closed_default = closed_default
        self.connect_timeout = connect_timeout
        self.read_timeout = read_timeout
        self.read_timeout_mode = read_timeout_mode
        self.retries = retries
        self.missing_tier_fallback = missing_tier_fallback
        self.length_as_unfinished = length_as_unfinished
        self.record_run_diagnostics = record_run_diagnostics


def file_sha256(path: str | Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def parse_live_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run one live five-policy comparison. The key is read only from the environment.")
    parser.add_argument("output")
    parser.add_argument("--key-env", default="MINIMAX_API_KEY")
    parser.add_argument("--spend-cap-cny", default="20")
    parser.add_argument("--deadline-minutes", type=float, default=90.0)
    parser.add_argument("--limit-tasks", type=int, default=0, help="reduced subset; recorded in the output")
    parser.add_argument("--max-completion-tokens", type=int, default=None, help="default 6000, the closed run")
    parser.add_argument("--tasks", default=None, help="task JSON path; default is the closed zlib set")
    parser.add_argument("--repeats", type=int, default=None, help="default 1")
    parser.add_argument("--task-ids", default=None, help="comma-separated ids in task-file order")
    parser.add_argument("--variant", default=None, help="labeled variant id; refuses measurement overrides")
    parser.add_argument("--dry-run", action="store_true", help="print the resolved plan and exit; no model request")
    parser.add_argument("--connect-timeout", default=None, type=float, help="default 10 seconds")
    parser.add_argument("--read-timeout", default=None, help="seconds, or 'scale' to grow the 150s default with the output cap")
    parser.add_argument("--retries", default=None, type=int, help="default 3 retries after the first attempt")
    parser.add_argument("--missing-tier-fallback", default=None, help="opt-in tier used when the chosen tier has no profile")
    parser.add_argument("--length-as-unfinished", action="store_true", help="score finish_reason length as unfinished; off by default")
    parser.add_argument(
        "--record-run-diagnostics",
        action="store_true",
        help="record monotonic and boottime elapsed beside wall_seconds and copy guard-abort reasons onto rows; off by default",
    )
    return parser.parse_args(argv)


def _flags_present(argv: list[str]) -> list[str]:
    found = []
    for flag in MEASUREMENT_FLAGS:
        for arg in argv:
            if arg == flag or arg.startswith(flag + "="):
                found.append(flag)
                break
    return found


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def load_variant_catalog(path: str | Path, repo: str | Path) -> dict[str, Any]:
    """Load the frozen catalog and refuse it if it disagrees with the committed rules."""
    catalog_path = Path(path)
    repo_path = Path(repo)
    data = json.loads(catalog_path.read_text(encoding="utf-8"))
    _require(data.get("spec") == VARIANT_SPEC_REL, "variant catalog spec path")
    _require(data.get("endpoint") == LIVE_ENDPOINT, "variant catalog endpoint")
    _require(data.get("tier_map") == LIVE_TIER_MAP, "variant catalog tier map")
    _require(data.get("no_t2") is True, "variant catalog must keep no T2")
    _require(data.get("savings_percent") is None, "variant catalog savings_percent must be null")
    _require(data.get("stable_improvement") is False, "variant catalog must not set stable_improvement")
    _require(Decimal(str(data.get("combined_spend_cap_cny"))) == Decimal("20"), "combined spend cap")
    _require(data.get("wall_clock_minutes_per_variant") == 90, "wall-clock cap")
    closed = data.get("closed_files_sha256")
    _require(closed == CLOSED_FILE_SHA256, "closed file hash map")
    for rel, digest in CLOSED_FILE_SHA256.items():
        _require(file_sha256(repo_path / rel) == digest, f"closed file changed: {rel}")
    cap_source = data.get("output_cap_source") or {}
    _require(cap_source.get("url") == OUTPUT_CAP_SOURCE_URL, "output cap source url")
    _require(cap_source.get("sha256") == OUTPUT_CAP_SOURCE_SHA256, "output cap source sha256")
    _require(cap_source.get("recommended") == DOCUMENTED_RECOMMENDED_TOKENS, "documented recommended cap")
    _require(cap_source.get("maximum") == DOCUMENTED_MAXIMUM_TOKENS, "documented maximum cap")
    _require(cap_source.get("chosen") == LARGER_CAP_TOKENS, "chosen cap")
    variants = data.get("variants")
    _require(isinstance(variants, list) and len(variants) == 3, "three variants")
    by_id = {}
    spend = Decimal(0)
    for variant in variants:
        ident = variant.get("id")
        _require(ident in PER_VARIANT_SPEND and ident not in by_id, f"variant id {ident}")
        by_id[ident] = variant
        _require(variant.get("savings_percent") is None, f"{ident} savings_percent")
        _require(variant.get("stable_improvement") is False, f"{ident} stable_improvement")
        _require(tuple(variant.get("policies") or ()) == FROZEN_POLICIES, f"{ident} policies")
        _require(Decimal(str(variant.get("spend_cap_cny"))) == PER_VARIANT_SPEND[ident], f"{ident} spend")
        _require(variant.get("deadline_minutes") == 90, f"{ident} deadline")
        _require(variant.get("runnable") is True, f"{ident} runnable")
        for locked in FROZEN_VARIANT_LOCK:
            _require(locked not in variant, f"{ident} must not set {locked}; a new live run needs a new frozen goal")
        spend += Decimal(str(variant["spend_cap_cny"]))
        task_path = repo_path / variant["tasks_file"]
        _require(task_path.is_file(), f"{ident} tasks file missing")
        digest = file_sha256(task_path)
        _require(digest == variant.get("tasks_sha256"), f"{ident} tasks sha256")
    _require(tuple(by_id) == VARIANT_IDS, "variant order")
    _require(spend == Decimal("20"), "per-variant caps must sum to 20")
    larger = by_id["larger-cap-zlib"]
    _require(larger["tasks_file"] == CLOSED_TASKS_REL, "larger-cap tasks file")
    _require(larger["tasks_sha256"] == CLOSED_TASKS_SHA256, "larger-cap must reuse the closed digest")
    _require(larger["task_ids"] is None, "larger-cap uses every task")
    _require(larger["repeats"] == 1, "larger-cap is one run")
    _require(larger["max_completion_tokens"] == LARGER_CAP_TOKENS, "larger-cap tokens")
    repeats = by_id["repeats-length-subset"]
    _require(repeats["tasks_file"] == CLOSED_TASKS_REL, "repeat tasks file")
    _require(repeats["tasks_sha256"] == CLOSED_TASKS_SHA256, "repeat tasks digest")
    _require(tuple(repeats["task_ids"]) == LENGTH_SUBSET, "repeat subset")
    _require(repeats["repeats"] == 3, "repeat count")
    _require(repeats["max_completion_tokens"] == 6000, "repeats keep the closed cap")
    lua = by_id["lua-base64-tasks"]
    _require(lua["tasks_file"] == "docs/a18/live/tasks_lua_base64_2026-12-04.json", "lua tasks file")
    _require(lua["task_ids"] is None, "lua variant uses its whole file")
    _require(lua["repeats"] == 1, "lua variant is one run")
    _require(lua["max_completion_tokens"] == 6000, "lua variant keeps the closed cap")
    _require("5.5" not in lua["tasks_file"], "lua 5.5 must not be substituted")
    return data


def select_tasks(tasks: list[dict[str, Any]], task_ids: tuple[str, ...] | None, limit: int) -> list[dict[str, Any]]:
    """Keep task-file order. An unknown id is an error, not a silent drop."""
    chosen = list(tasks)
    if task_ids:
        if len(task_ids) != len(set(task_ids)):
            raise ValueError("duplicate task ids")
        known = {task["task_id"] for task in tasks}
        missing = [task_id for task_id in task_ids if task_id not in known]
        if missing:
            raise ValueError("unknown task ids: " + ", ".join(missing))
        wanted = set(task_ids)
        chosen = [task for task in tasks if task["task_id"] in wanted]
        if [task["task_id"] for task in chosen] != list(task_ids):
            raise ValueError("task ids are not in task-file order: " + ", ".join(task_ids))
    if limit:
        if limit < 0:
            raise ValueError("limit-tasks must be >= 0")
        chosen = chosen[:limit]
    if not chosen:
        raise ValueError("no tasks selected")
    return chosen


def _request_timing(args: argparse.Namespace, tokens: int) -> tuple[float, float, str, int, str | None]:
    if args.connect_timeout is None:
        connect = DEFAULT_CONNECT_TIMEOUT
    else:
        connect = float(args.connect_timeout)
        if connect <= 0:
            raise ValueError("connect timeout must be positive")
    if args.read_timeout is None:
        read = DEFAULT_READ_TIMEOUT
        mode = "default"
    elif str(args.read_timeout).strip().lower() == "scale":
        read = scaled_read_timeout(tokens)
        mode = "scale"
    else:
        read = float(args.read_timeout)
        mode = "explicit"
        if read <= 0:
            raise ValueError("read timeout must be positive")
    if args.retries is None:
        retries = DEFAULT_RETRIES
    else:
        retries = int(args.retries)
        if retries < 0:
            raise ValueError("retries must be >= 0")
    fallback = None if args.missing_tier_fallback is None else str(args.missing_tier_fallback).strip()
    if fallback is not None and fallback not in FALLBACK_TIERS:
        raise ValueError("missing-tier-fallback must be one of " + ", ".join(FALLBACK_TIERS))
    return connect, read, mode, retries, fallback


def plan_from_args(args: argparse.Namespace, argv: list[str], repo: Path) -> RunPlan:
    if args.variant:
        present = _flags_present(argv)
        if present:
            raise ValueError("frozen variant does not take measurement overrides: " + ", ".join(present))
        catalog = load_variant_catalog(repo / VARIANT_CATALOG_REL, repo)
        match = [item for item in catalog["variants"] if item["id"] == args.variant]
        if len(match) != 1:
            known = ", ".join(item["id"] for item in catalog["variants"])
            raise ValueError(f"unknown variant {args.variant}; known: {known}")
        variant = match[0]
        task_ids = tuple(variant["task_ids"]) if variant["task_ids"] else None
        return RunPlan(
            variant_id=variant["id"],
            tasks_file=repo / variant["tasks_file"],
            tasks_file_rel=variant["tasks_file"],
            task_ids=task_ids,
            repeats=int(variant["repeats"]),
            max_completion_tokens=int(variant["max_completion_tokens"]),
            spend_cap_cny=str(variant["spend_cap_cny"]),
            deadline_minutes=float(variant["deadline_minutes"]),
            limit_tasks=0,
            spec=VARIANT_SPEC_REL,
            endpoint=LIVE_ENDPOINT,
            tier_map=dict(LIVE_TIER_MAP),
            output=args.output,
            key_env=args.key_env,
            dry_run=bool(args.dry_run),
            closed_default=False,
            connect_timeout=DEFAULT_CONNECT_TIMEOUT,
            read_timeout=DEFAULT_READ_TIMEOUT,
            read_timeout_mode="default",
            retries=DEFAULT_RETRIES,
            missing_tier_fallback=None,
            length_as_unfinished=False,
            record_run_diagnostics=False,
        )
    if args.max_completion_tokens is not None and args.max_completion_tokens < 1:
        raise ValueError("max_completion_tokens must be >= 1")
    if args.repeats is not None and args.repeats < 1:
        raise ValueError("repeats must be >= 1")
    if args.limit_tasks < 0:
        raise ValueError("limit-tasks must be >= 0")
    tokens = 6000 if args.max_completion_tokens is None else int(args.max_completion_tokens)
    repeats = 1 if args.repeats is None else int(args.repeats)
    tasks_rel = CLOSED_TASKS_REL if args.tasks is None else str(args.tasks)
    task_ids = None
    if args.task_ids:
        task_ids = tuple(part.strip() for part in str(args.task_ids).split(",") if part.strip())
        if not task_ids:
            raise ValueError("task-ids was empty")
    tasks_path = Path(tasks_rel)
    if not tasks_path.is_absolute():
        tasks_path = repo / tasks_rel
    connect, read, read_mode, retries, fallback = _request_timing(args, tokens)
    closed = (
        tokens == 6000
        and repeats == 1
        and task_ids is None
        and args.limit_tasks == 0
        and str(args.spend_cap_cny) == "20"
        and float(args.deadline_minutes) == 90.0
        and tasks_rel == CLOSED_TASKS_REL
        and connect == DEFAULT_CONNECT_TIMEOUT
        and read == DEFAULT_READ_TIMEOUT
        and read_mode == "default"
        and retries == DEFAULT_RETRIES
        and fallback is None
        and not bool(args.length_as_unfinished)
        and not bool(args.record_run_diagnostics)
    )
    return RunPlan(
        variant_id=None,
        tasks_file=tasks_path,
        tasks_file_rel=tasks_rel,
        task_ids=task_ids,
        repeats=repeats,
        max_completion_tokens=tokens,
        spend_cap_cny=str(args.spend_cap_cny),
        deadline_minutes=float(args.deadline_minutes),
        limit_tasks=int(args.limit_tasks),
        spec=CLOSED_SPEC_REL if closed else None,
        endpoint=LIVE_ENDPOINT,
        tier_map=dict(LIVE_TIER_MAP),
        output=args.output,
        key_env=args.key_env,
        dry_run=bool(args.dry_run),
        closed_default=closed,
        connect_timeout=connect,
        read_timeout=read,
        read_timeout_mode=read_mode,
        retries=retries,
        missing_tier_fallback=fallback,
        length_as_unfinished=bool(args.length_as_unfinished),
        record_run_diagnostics=bool(args.record_run_diagnostics),
    )


def resolve_plan(argv: list[str], repo: Path) -> RunPlan:
    try:
        return plan_from_args(parse_live_args(argv), argv, repo)
    except ValueError as exc:
        raise SystemExit(str(exc)) from exc


def repeat_agreement(runs: list[dict[str, Any]]) -> dict[str, Any]:
    """Whether `correct` matches across the pre-declared repeats.

    This is a description of agreement. It does not set stable_improvement.
    """
    if len(runs) < 2:
        return {
            "repeats": len(runs),
            "compared": False,
            "stable_improvement": False,
            "note": "Fewer than two repeats. stable_improvement stays false.",
        }
    by_task: dict[str, list[bool]] = {}
    for run in runs:
        for row in run["rows"]:
            by_task.setdefault(row["task_id"], []).append(bool(row["correct"]))
    per_task = []
    for task_id, flags in by_task.items():
        per_task.append({
            "task_id": task_id,
            "correct": flags,
            "agree": len(flags) == len(runs) and len(set(flags)) == 1,
        })
    return {
        "repeats": len(runs),
        "compared": True,
        "tasks": len(per_task),
        "agreeing": sum(1 for item in per_task if item["agree"]),
        "disagreeing": sum(1 for item in per_task if not item["agree"]),
        "per_task": per_task,
        "stable_improvement": False,
        "note": "Agreement of the correct bit across the pre-declared repeats. It is not an improvement and it is not a savings claim.",
    }


def dry_run_summary(plan: RunPlan, tasks: list[dict[str, Any]], tasks_sha256: str) -> dict[str, Any]:
    summary = {
        "dry_run": True,
        "executed": False,
        "model_calls": 0,
        "variant_id": plan.variant_id,
        "labeled_variant": plan.variant_id is not None,
        "tasks_file": plan.tasks_file_rel,
        "tasks_sha256": tasks_sha256,
        "tasks_selected": len(tasks),
        "task_ids": [task["task_id"] for task in tasks],
        "repeats": plan.repeats,
        "max_completion_tokens": plan.max_completion_tokens,
        "spend_cap_cny": plan.spend_cap_cny,
        "deadline_minutes": plan.deadline_minutes,
        "endpoint": plan.endpoint,
        "tier_map": plan.tier_map,
        "no_t2_profile": True,
        "savings_percent": None,
        "stable_improvement": False,
        "spec": plan.spec,
        "closed_default": plan.closed_default,
    }
    if plan.connect_timeout != DEFAULT_CONNECT_TIMEOUT:
        summary["connect_timeout"] = plan.connect_timeout
    if plan.read_timeout_mode != "default" or plan.read_timeout != DEFAULT_READ_TIMEOUT:
        summary["read_timeout"] = plan.read_timeout
        summary["read_timeout_mode"] = plan.read_timeout_mode
    if plan.retries != DEFAULT_RETRIES:
        summary["retries"] = plan.retries
    if plan.missing_tier_fallback:
        summary["missing_tier_fallback"] = plan.missing_tier_fallback
    if plan.length_as_unfinished:
        summary["length_as_unfinished"] = True
    if plan.record_run_diagnostics:
        summary["record_run_diagnostics"] = True
    return summary


ABORT_MARKER = "aborted before request: "


def clock_snapshot() -> dict[str, float | None]:
    """Read the three clocks used to tell suspend or a clock step from running time.

    ``wall`` is CLOCK_REALTIME: it advances during suspend and moves if the clock is set.
    ``monotonic`` is CLOCK_MONOTONIC: it stops during suspend and ignores clock sets.
    ``boottime`` is CLOCK_BOOTTIME: it advances during suspend and ignores clock sets.
    So wall ahead of boottime points to a clock step, and boottime ahead of
    monotonic points to suspend. boottime is None where the platform lacks it.
    """
    boottime = None
    clock_id = getattr(time, "CLOCK_BOOTTIME", None)
    if clock_id is not None:
        try:
            boottime = time.clock_gettime(clock_id)
        except OSError:
            boottime = None
    return {"wall": time.time(), "monotonic": time.monotonic(), "boottime": boottime}


def clock_diagnostics(start: dict[str, float | None], end: dict[str, float | None]) -> dict[str, Any]:
    """Elapsed time on each clock between two snapshots. Diagnostic only; no verdict."""
    wall = float(end["wall"]) - float(start["wall"])
    mono = float(end["monotonic"]) - float(start["monotonic"])
    boot = None
    if start.get("boottime") is not None and end.get("boottime") is not None:
        boot = float(end["boottime"]) - float(start["boottime"])
    return {
        "wall_elapsed_seconds": wall,
        "monotonic_elapsed_seconds": mono,
        "boottime_elapsed_seconds": boot,
        "wall_minus_monotonic_seconds": wall - mono,
        "boottime_minus_monotonic_seconds": None if boot is None else boot - mono,
        "wall_minus_boottime_seconds": None if boot is None else wall - boot,
        "note": (
            "wall is CLOCK_REALTIME, monotonic is CLOCK_MONOTONIC, boottime is CLOCK_BOOTTIME. "
            "monotonic excludes suspend; boottime and wall include it; only wall moves when the clock is set. "
            "These are diagnostics, not a savings figure."
        ),
    }


def _rows_of(policy_record: dict[str, Any]) -> list[dict[str, Any]]:
    if isinstance(policy_record.get("repeats"), list):
        return [row for run in policy_record["repeats"] for row in run.get("rows") or []]
    return list(policy_record.get("rows") or [])


def copy_abort_reasons(policies_out: dict[str, Any]) -> int:
    """Copy a guard-abort reason onto rows whose final call was aborted and whose reason is empty.

    Scoring is not changed: finished, correct, and length_scored_unfinished stay as scored.
    Rows that already carry a reason are left alone. Returns the number of rows changed.
    """
    changed = 0
    for policy_record in policies_out.values():
        if not isinstance(policy_record, dict):
            continue
        for row in _rows_of(policy_record):
            calls = row.get("calls") or []
            if not calls or row.get("reason"):
                continue
            error = str(calls[-1].get("error") or "")
            at = error.find(ABORT_MARKER)
            if at == -1:
                continue
            reason = error[at:].strip()
            row["reason"] = reason
            row["abort_reason"] = reason
            changed += 1
    return changed


def failed_attempt_retries_total(attempts: list[dict[str, Any]]) -> int:
    """Retries inside fully failed calls. The first attempt of each call is not a retry."""
    return sum(1 for entry in attempts if int(entry.get("attempt") or 1) > 1)


def seal_record_text(record: dict[str, Any], secrets: list[str]) -> str:
    """Serialize a record and refuse to return it if a secret survives redaction."""
    text = json.dumps(record, indent=1, ensure_ascii=False, default=str)
    text = redact(text, secrets)
    for secret in secrets:
        if secret and secret in text:
            raise ValueError("refusing to write: key present")
    if not text.endswith("\n"):
        text += "\n"
    return text
