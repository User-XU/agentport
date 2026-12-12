"""Machine-readable restrictions. A valid policy never grants an action."""

from __future__ import annotations

import json
import os
from pathlib import Path

from context_io import checked

POLICY_PATH = "instructions/policy.json"
SCHEMA = "agentport/policy/1"

# A closed profile. New fields or weaker values require an explicit schema review.
REQUIRED = {
    "schema": SCHEMA,
    "git": {name: "explicit_request" for name in ("commit", "push", "branch", "merge")},
    "memory": {"persistent_write": "explicit_authorization"},
    "context": {"cross_project_history": "explicit_scope"},
    "project": {"initialize": "explicit_request"},
}


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate field in context policy")
        result[key] = value
    return result


def load_policy(root: Path, *, required: bool = True) -> dict | None:
    if root.resolve() != Path(os.path.abspath(root)):
        raise ValueError("Select a direct public directory")
    path = checked(root, POLICY_PATH)
    if not required and not path.exists():
        return None
    if not path.is_file() or path.stat().st_size > 4096:
        raise ValueError("Missing or oversized context policy")
    try:
        data = json.loads(path.read_bytes().decode("utf-8"), object_pairs_hook=unique_object)
    except (ValueError, RecursionError):
        raise ValueError("Invalid context policy JSON or duplicate fields") from None
    if data != REQUIRED:
        raise ValueError("Unsupported or incomplete context policy")
    return data


def describe(policy: dict) -> str:
    """Render only this validated profile. Wording is never a validation input."""
    if policy != REQUIRED:
        raise ValueError("Unsupported context policy")
    return ("提交、推送、建分支、合并及项目初始化仅按本次明确要求分别执行。"
            "长期写入须有相应授权，跨项目读取历史须明确范围。")


def run(args):
    if args.public is None:
        policy = REQUIRED
    else:
        root = Path(args.public).expanduser().absolute()
        policy = load_policy(root)
    print(describe(policy) if args.format == "markdown"
          else json.dumps(policy, ensure_ascii=False, indent=2))
    return 0


def add_policy_command(subparsers):
    cmd = subparsers.add_parser("policy", help="Check a public policy or print the supported profile")
    source = cmd.add_mutually_exclusive_group(required=True)
    source.add_argument("--public", help="Validate instructions/policy.json under this directory")
    source.add_argument("--example", action="store_true", help="Print the profile without reading local files")
    cmd.add_argument("--format", choices=["json", "markdown"], default="json")
    cmd.set_defaults(func=run)
