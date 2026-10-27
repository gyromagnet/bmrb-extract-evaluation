"""Structured, streaming progress for explicit evidence submissions.

Only caller-provided stage labels and safe diagnostic summaries are emitted;
session tokens and raw HTTP request URLs are never included.
"""

from __future__ import annotations

import json
import os
import re
import sys
import time
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from typing import TYPE_CHECKING, TextIO

if TYPE_CHECKING:
    from pathlib import Path

StageCallback = Callable[[str, str, str], None]
STATES = {"started", "running", "completed", "warning", "failed", "skipped"}
HEARTBEAT_SECONDS = 30


class StageReporter:
    """Persist each transition immediately and print it on stderr."""

    def __init__(self, path: Path, *, json_events: bool = False, stream: TextIO | None = None) -> None:
        self.path = path
        self.json_events = json_events
        self.stream = stream if stream is not None else sys.stderr
        self.events: list[dict[str, str]] = []
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def emit(self, instance: str, stage: str, state: str, detail: str = "") -> None:
        if state not in STATES:
            msg = f"Invalid progress state: {state}"
            raise ValueError(msg)
        event = {
            "at": datetime.now(UTC).isoformat(),
            "instance": instance,
            "stage": stage,
            "state": state,
            "detail": detail,
        }
        line = json.dumps(event, sort_keys=True, ensure_ascii=False)
        with self.path.open("a", encoding="utf-8") as handle:
            handle.write(line + "\n")
            handle.flush()
            os.fsync(handle.fileno())
        self.events.append(event)
        if self.json_events:
            print(line, file=self.stream, flush=True)
        else:
            suffix = f" — {detail}" if detail else ""
            print(f"[{instance}] {stage}: {state}{suffix}", file=self.stream, flush=True)

    def for_instance(self, instance: str) -> StageCallback:
        def report(stage: str, state: str, detail: str = "") -> None:
            self.emit(instance, stage, state, detail)

        return report

    def events_for(self, instance: str) -> list[dict[str, str]]:
        return [event for event in self.events if event["instance"] == instance]


_TASK = re.compile(r"starting op .* - task (__[A-Za-z0-9_]+)")


def follow_local_log[Result](
    operation: Callable[[], Result], log: Path, report: StageCallback, *, interval: float = 0.5
) -> Result:
    """Stream meaningful NmrDpUtility task/error lines while Docker executes.

    Task starts are observations, not proof of task completion. The final
    conversion result, not raw stdout, determines success or failure.
    """
    position = 0
    started = time.monotonic()
    heartbeat = started

    def read_new_lines() -> None:
        nonlocal position
        if not log.is_file():
            return
        with log.open(encoding="utf-8", errors="replace") as handle:
            handle.seek(position)
            lines = handle.readlines()
            position = handle.tell()
        for line in lines:
            name = _TASK.search(line)
            if name is not None:
                report(f"driver.{name.group(1)}", "running", "NmrDpUtility task entered")
            elif "++ Error" in line or "Traceback (most recent call last)" in line:
                message = " ".join(line.split())[:240]
                report("driver.diagnostic", "warning", message)

    with ThreadPoolExecutor(max_workers=1) as executor:
        future = executor.submit(operation)
        while not future.done():
            read_new_lines()
            now = time.monotonic()
            if now - heartbeat >= HEARTBEAT_SECONDS:
                report("conversion.nmr", "running", f"{int(now - started)}s elapsed")
                heartbeat = now
            time.sleep(interval)
        read_new_lines()
        return future.result()
