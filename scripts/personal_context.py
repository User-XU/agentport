"""Build a small, read-only user context. No project or provider discovery."""

from __future__ import annotations

import hashlib
import json
from datetime import date
from pathlib import Path
import re
import sys

from context_io import checked
from context_policy import describe, load_policy
from context_privacy import risk
from handoff import LOGS, read_entry

START = "<!-- agentport:portable:start -->"
END = "<!-- agentport:portable:end -->"
DOCUMENTS = ("instructions/README.md", "memory/MEMORY.md")


def source_text(root: Path, name: str) -> str:
    path = checked(root, name)
    if not path.is_file() or path.stat().st_size > 256_000:
        raise ValueError("Missing or oversized personal context source")
    return path.read_text(encoding="utf-8")


def marked(raw: str, start: str, end: str) -> str:
    lines = raw.splitlines()
    if raw.count(start) != 1 or raw.count(end) != 1 or start not in lines or end not in lines:
        raise ValueError("Expected one portable section per source")
    section = "\n".join(lines[lines.index(start) + 1 : lines.index(end)]).strip()
    if not section or "<!--" in section or len(section) > 4096 or risk(section):
        raise ValueError("Invalid or sensitive portable section. Review the source locally")
    return section


def excerpt(root: Path, name: str) -> tuple[str, str]:
    raw = source_text(root, name)
    lines = raw.splitlines()
    section = marked(raw, START, END)
    if not lines or lines[0] != "---" or "---" not in lines[1:]:
        raise ValueError("Expected a dated Markdown source")
    metadata = lines[1 : lines.index("---", 1)]
    stamps = [line[9:] for line in metadata if re.fullmatch(r"updated: \d{4}-\d{2}-\d{2}", line)]
    try:
        if len(stamps) != 1:
            raise ValueError
        return section, date.fromisoformat(stamps[0]).isoformat()
    except ValueError:
        raise ValueError("Missing or invalid date on personal context") from None


def user_context(root: Path, *, require_policy: bool = False) -> dict:
    """Derive only marked text. The fingerprint excludes unselected private text."""
    sections = [excerpt(root, name) for name in DOCUMENTS]
    body = "\n\n".join(content for content, _ in reversed(sections))
    policy = load_policy(root, required=require_policy)
    if policy is not None:
        body += "\n\n" + describe(policy)
    return {
        **({"policy": policy} if policy is not None else {}),
        "revision": hashlib.sha256(body.encode()).hexdigest()[:20],
        "updated": max(day for _, day in sections),
        "body": body,
    }


def render(
    root: Path, project: Path | None, task: str | None, layout: str, fmt: str, budget: int,
    *, require_policy: bool = False,
) -> str:
    from context_commands import layout_for, SOURCES

    if project is None and task is not None:
        raise ValueError("Choose an explicit --project before selecting a task")
    personal = user_context(root, require_policy=require_policy)
    data = {"schema": "agentport/context/1", "personal": personal}
    parts = [
        "# 个人协作上下文",
        personal["body"],
        f"摘自个人规则与协作偏好，更新于 {personal['updated']}。",
    ]
    if project is not None:
        if project.is_symlink() or not project.is_dir():
            raise ValueError("Choose a valid local project folder")
        if layout == "auto" and not any(
            checked(project, files[0]).exists() for files in SOURCES.values()
        ):
            if task is not None:
                raise ValueError("This folder has no recognized task log. Supply a reviewed handoff.")
            # Plain folders inherit the same personal context, without initialization.
            raw = ""
        else:
            layout = layout_for(project, layout)
            raw = source_text(project, SOURCES[layout][0])
        start = "<!-- agentport:project:start -->"
        end = "<!-- agentport:project:end -->"
        note = "本项目已有规则继续生效。请核对当前入口、资料范围和验收标准。"
        if "agentport:project:" in raw:
            note += "\n\n" + marked(raw, start, end)
        else:
            note += "项目未标注可携带的内容，未导出项目原文。"
        data["project"] = {"guidance": note}
        parts.extend(["## 当前项目", note])
        if task is not None:
            entry = read_entry(project, layout, task)
            data["handoff"] = entry.data()
            data["notice"] = "History only. Check current evidence and authorization before acting."
            parts.extend(
                ["## 本次任务的历史交接", "历史进度仅供核对，不代表新的授权。", entry.markdown()]
            )
    if fmt == "json":
        result = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    else:
        result = "\n\n".join(parts)
    result += "\n"
    if len(result.encode("utf-8")) > budget:
        raise ValueError("Budget too small for a complete personal context")
    return result


def run(args) -> int:
    project = Path(args.project).expanduser() if args.project else None
    text = render(
        Path(args.public).expanduser(), project, args.task, args.layout, args.format, args.budget,
        require_policy=args.require_policy,
    )
    sys.stdout.buffer.write(text.encode("utf-8"))
    return 0


def add_personal_command(parsers):
    cli = parsers.add_parser("context", help="Read marked preferences and optionally one project task")
    cli.add_argument(
        "--public", required=True, help="Explicit directory containing instructions and memory"
    )
    cli.add_argument("--require-policy", action="store_true", help="Require the validated delivery policy")
    cli.add_argument("--project", help="One explicit project. Include only marked local guidance")
    cli.add_argument("--task", help="Exact slug, only with --project")
    cli.add_argument("--layout", choices=["auto", *LOGS], default="auto")
    cli.add_argument("--budget", type=int, default=4096, help="Maximum output bytes")
    cli.add_argument("--format", choices=["markdown", "json"], default="markdown")
    cli.set_defaults(func=run)
