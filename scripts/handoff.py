"""Portable six-field Markdown handoffs. Logs are append-only historical data."""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from context_io import checked, locked_log
from evolve_memory import safe_text

FIELDS = ("目标", "范围", "已验证", "证据", "待核实", "下一步")
TASK = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
HEADER = re.compile(r"## \[(\d{4}-\d{2}-\d{2})\] handoff \| (.+)")
MARKER = re.compile(r"^##\s+.*?\bhandoff\s*\|\s*(\S+)")
FENCE = re.compile(r"^ {0,3}([~\x60]{3,})(.*)$")
LOGS = {"project": ".agent-context/logs/LOG.md", "knowledge": "log.md"}


def valid_task(task: str) -> None:
    if len(task) > 64 or not TASK.fullmatch(task) or not safe_text(task):
        raise ValueError("Use a lowercase task slug up to 64 characters")


@dataclass(frozen=True)
class Entry:
    task: str
    day: date
    values: tuple[str, ...]
    line: int

    def markdown(self) -> str:
        rows = [f"## [{self.day}] handoff | {self.task}", ""]
        rows.extend(f"- **{k}** {v}" for k, v in zip(FIELDS, self.values))
        return "\n".join(rows)

    @property
    def revision(self) -> str:
        return hashlib.sha256(self.markdown().encode()).hexdigest()[:20]

    def data(self) -> dict:
        return {
            "task": self.task,
            "date": str(self.day),
            "revision": self.revision,
            "fields": dict(zip(FIELDS, self.values)),
        }


def parse(lines, task: str, start: int = 1) -> Entry:
    valid_task(task)
    rows = [line.rstrip() for line in lines if line.strip()]
    if len(rows) != 7 or any(len(row) > 240 for row in rows):
        raise ValueError("Expected exactly six nonempty fields, up to 240 characters each")
    match = HEADER.fullmatch(rows[0])
    if not match or match[2] != task:
        raise ValueError("Invalid header or task mismatch")
    try:
        day = date.fromisoformat(match[1])
    except ValueError:
        raise ValueError("Invalid handoff date") from None
    values = []
    for key, row in zip(FIELDS, rows[1:]):
        prefix = f"- **{key}** "
        if not row.startswith(prefix) or not row[len(prefix) :].strip():
            raise ValueError(f"Missing or misplaced field {key}")
        if not safe_text(row):
            raise ValueError("Review sensitive content or a private path before sharing")
        values.append(row[len(prefix) :].strip())
    return Entry(task, day, tuple(values), start)


def latest(lines, task: str | None) -> Entry | None:
    """Ignore fenced examples. Malformed latest records supersede all older ones."""
    explicit = task is not None
    if explicit:
        valid_task(task)
    record = None
    active = False
    fence = ""
    start = 0
    for number, raw in enumerate(lines, 1):
        line = raw.rstrip()
        match = FENCE.match(line)
        if fence:
            if line.strip().strip(fence[0]) == "" and len(line.strip()) >= len(fence):
                fence = ""
            continue
        if match and len(set(match[1])) == 1:
            fence = match[1]
            if active:
                record.append("invalid fenced content")
                active = False
            continue
        if re.match(r"^#{1,2}\s", line):
            marker = MARKER.match(line)
            if marker and not explicit:
                if task is not None and task != marker[1]:
                    raise ValueError("Multiple tasks. Specify the intended task to resume")
                task = marker[1]
                valid_task(task)
            active = bool(marker and marker[1] == task)
            if active:
                record, start = [line], number
        elif active and line and len(record) < 8:
            record.append(line[:241])
    if fence:
        raise ValueError("Unclosed Markdown fence in log. Inspect before resuming")
    return parse(record, task, start) if record is not None else None


def read_entry(root: Path, layout: str, task: str | None) -> Entry:
    with checked(root, LOGS[layout]).open(encoding="utf-8") as stream:
        entry = latest(stream, task)
    if entry is None:
        raise ValueError("No matching handoff")
    return entry


def record(root: Path, layout: str, entry: Entry, base: str | None, write: bool) -> dict:
    """Preview by default. Require an explicit observed revision for an append."""
    path = checked(root, LOGS[layout])
    with locked_log(path) if write else path.open(encoding="utf-8") as stream:
        current = latest(stream, entry.task)
        observed = current.revision if current else "new"
        if current and entry.day < current.day:
            raise ValueError("Backdated handoff refused")
        if write and base != observed:
            raise ValueError("Stale or missing base. Review the latest revision first")
        status = "unchanged" if observed == entry.revision else "preview"
        if write and status == "preview":
            stream.write("\n\n" + entry.markdown() + "\n")
            status = "appended"
    return {"status": status, "base": observed, **entry.data()}
