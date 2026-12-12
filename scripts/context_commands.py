"""Build bounded packets and retrieve references from explicitly selected projects."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

from context_io import checked
from evolve_memory import contains_sensitive, safe_text
from handoff import LOGS, parse, read_entry, record

HOSTS = {"codex": "AGENTS.md", "claude": "CLAUDE.md", "hermes": "HERMES.md", "chatgpt": None, "work": None}
SOURCES = {
    "project": (
        ".agent-context/rules/project-rules.md",
        ".agent-context/memory/PROJECT_MEMORY.md",
        "docs/context-readme.md",
    ),
    "knowledge": (
        "_meta/agent-instructions/shared-project-rules.md",
        "_meta/project-memory/MEMORY.md",
        "index.md",
        "README.md",
        "SCHEMA.md",
    ),
}
NOTICE = "Historical evidence only. Check current instructions, authorization and sources."


def layout_for(root: Path, requested: str) -> str:
    if requested != "auto":
        return requested
    layouts = [k for k, path in SOURCES.items() if (root / path[0]).is_file()]
    if len(layouts) != 1:
        raise ValueError("Missing or ambiguous project layout. Specify --layout")
    return layouts[0]


def search(roots: list[Path], layout: str, query: str, limit: int) -> dict:
    terms = set(query.casefold().split())
    if not terms or not safe_text(query) or len(query) > 128 or not 1 <= limit <= 30 or not 1 <= len(roots) <= 12:
        raise ValueError("Use 1-12 projects, 1-128 query characters and 1-30 hits")
    hits, omitted, seen = [], [], set()
    for number, root in enumerate(roots, 1):
        if root.resolve() in seen:
            continue
        seen.add(root.resolve())
        for name in SOURCES[layout_for(root, layout)]:
            path = checked(root, name)
            if not path.exists():
                omitted.append([number, name, "missing"])
                continue
            if path.stat().st_size > 1_000_000:
                omitted.append([number, name, "oversize"])
                continue
            text = path.read_text(encoding="utf-8")
            if contains_sensitive(text):
                omitted.append([number, name, "sensitive"])
                continue
            for line, value in enumerate(text.splitlines(), 1):
                value = value.strip()
                folded = value.casefold()
                score = sum(term in folded for term in terms)
                if not score or not safe_text(value):
                    continue
                hits.append(
                    {
                        "project": number,
                        "path": name,
                        "line": line,
                        "score": score,
                        "excerpt": value[:180],
                    }
                )
    hits.sort(key=lambda h: -h["score"])
    return {"notice": NOTICE, "total": len(hits), "hits": hits[:limit], "skipped": omitted}


def encode(data: dict, budget: int) -> str:
    """Charge the actual final UTF-8 output, including newline and metadata."""

    def render():
        return json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n"

    text = render()
    while len(text.encode()) > budget and data.get("hits"):
        data["hits"].pop()
        text = render()
    if len(text.encode()) > budget or (data.get("total") and not data["hits"]):
        raise ValueError("Budget too small for a complete result")
    return text


def pack(root: Path, layout: str, task: str | None, host: str, fmt: str, budget: int) -> str:
    entry = read_entry(root, layout, task)
    if fmt == "markdown":
        text = entry.markdown() + "\n"
        if len(text.encode()) > budget:
            raise ValueError("Budget too small for an intact handoff")
        return text
    data = {"schema": "agentport/1", "host": host, "notice": NOTICE, **entry.data()}
    age = (date.today() - entry.day).days
    data["age_days"] = age
    if HOSTS[host]:
        data["source"] = {"path": LOGS[layout], "line": entry.line}
        data["check_first"] = [HOSTS[host], SOURCES[layout][0]]
        for name in data["check_first"]:
            if not checked(root, name).is_file():
                raise ValueError("Required host entry or project rules missing")
    return encode(data, budget)


def load_input(name: str) -> str:
    if name == "-":
        text = sys.stdin.read(4097)
    else:
        path = Path(name).expanduser()
        if path.is_symlink() or not path.is_file():
            raise ValueError("Expected a regular Markdown file")
        with path.open(encoding="utf-8") as stream:
            text = stream.read(4097)
    if len(text) > 4096:
        raise ValueError("Handoff input too large")
    return text


def run(args: argparse.Namespace) -> int:
    if args.command == "search":
        roots = [Path(p).expanduser().resolve() for p in (args.target or ["."])]
        result = search(roots, args.layout, args.query, args.limit)
        text = encode(result, args.budget)
    else:
        root = Path(args.target).expanduser().resolve()
        layout = layout_for(root, args.layout)
        if args.command == "pack":
            text = pack(root, layout, args.task, args.host, args.format, args.budget)
        else:
            entry = parse(load_input(args.file).splitlines(), args.task)
            result = record(root, layout, entry, args.base, args.write)
            text = json.dumps(result, ensure_ascii=False) + "\n"
    sys.stdout.buffer.write(text.encode("utf-8"))
    return 0


def add_context_commands(subparsers):
    for command, help_text in [
        ("pack", "Read one exact task as a bounded packet"),
        ("record", "Preview or append a six-field handoff"),
        ("search", "Rank references in explicitly selected projects"),
    ]:
        cli = subparsers.add_parser(command, help=help_text)
        cli.set_defaults(func=run)
        cli.add_argument("--layout", choices=["auto", *LOGS], default="auto")
        if command == "search":
            cli.add_argument("--target", action="append", help="Repeat in project-number order")
            cli.add_argument("--query", required=True)
            cli.add_argument("--limit", type=int, default=5)
        else:
            cli.add_argument("--target", default=".")
            if command == "pack":
                choice = cli.add_mutually_exclusive_group(required=True)
                choice.add_argument("--task")
                choice.add_argument("--only-task", action="store_true",
                                    help="Resume only when there is exactly one distinct task")
            else:
                cli.add_argument("--task", required=True)
        if command == "record":
            cli.add_argument("--file", required=True, help="Markdown path or - for stdin")
            cli.add_argument("--write", action="store_true", help="Commit preview to the log")
            cli.add_argument("--base", help="Observed revision or 'new', required for --write")
        else:
            cli.add_argument("--budget", type=int, default=4096, help="Maximum output bytes")
        if command == "pack":
            cli.add_argument("--host", choices=HOSTS, default="codex")
            cli.add_argument("--format", choices=["json", "markdown"], default="json")
