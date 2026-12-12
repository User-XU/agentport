"""A single personal baseline across independent project scopes and hosts."""

import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

BASE = Path(__file__).resolve().parents[1]
CLI = BASE / "scripts/agentport.py"


def invoke(cwd, *args, ok=True):
    result = subprocess.run(
        [sys.executable, "-B", str(CLI), *map(str, args)], cwd=cwd, capture_output=True
    )
    if ok:
        assert result.returncode == 0, result.stderr
        return result.stdout
    assert result.returncode != 0 and not result.stdout
    return result.stderr


def personal(content):
    return (
        "---\nupdated: 2026-01-01\n---\nDO-NOT-SHARE\n"
        "<!-- agentport:portable:start -->\n"
        + content
        + "\n<!-- agentport:portable:end -->\nprivate history\n"
    )


class PersonalContext(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.public = self.root / "public"
        self.rules = self.public / "instructions/README.md"
        self.memory = self.public / "memory/MEMORY.md"
        for path, value in ((self.rules, "Verify first"), (self.memory, "中文")):
            path.parent.mkdir(parents=True)
            path.write_text(personal(value), encoding="utf-8")
        self.cmd = ["context", "--public", self.public, "--format", "json"]

    def project(self, name):
        path = self.root / name
        invoke(self.root, "init-project", "--target", path)
        rules = path / ".agent-context/rules/project-rules.md"
        rules.write_text(
            "do not expose the whole file\n<!-- agentport:project:start -->\n"
            + name
            + " rules\n<!-- agentport:project:end -->\n",
            encoding="utf-8",
        )
        sample = (BASE / "examples/ranking-demo.md").read_text(encoding="utf-8")
        log = path / ".agent-context/logs/LOG.md"
        log.write_text(sample.replace("比较重排", name + " result"), encoding="utf-8")
        return path

    def test_every_project_keeps_its_own_scope(self):
        one, two = self.project("alpha"), self.project("beta")
        shared = json.loads(invoke(self.root, *self.cmd))
        self.assertEqual(set(shared), {"schema", "personal"})
        for active, other in ((one, two), (two, one)):
            self.assertEqual(shared, json.loads(invoke(active, *self.cmd)))
            cmd = [*self.cmd, "--project", active]
            project_only = json.loads(invoke(other, *cmd))
            self.assertEqual(shared["personal"], project_only["personal"])
            self.assertIn(active.name + " rules", project_only["project"]["guidance"])
            self.assertNotIn("handoff", project_only)
            packet = json.loads(invoke(other, *cmd, "--task", "ranking-demo"))
            self.assertEqual(project_only["project"], packet["project"])
            self.assertEqual(shared["personal"], packet["personal"])
            self.assertIn(active.name + " result", packet["handoff"]["fields"]["目标"])
            for excluded in (
                other.name,
                "DO-NOT-SHARE",
                "private history",
                "whole file",
                str(self.root),
            ):
                self.assertNotIn(excluded, str(packet))

    def test_shared_update_propagates_preserving_local_rules(self):
        projects = [self.project(key) for key in ("north", "south")]

        def read_project(path):
            return json.loads(invoke(path, *self.cmd, "--project", path))

        before = [read_project(p) for p in projects]
        self.memory.write_text(personal("New style"), encoding="utf-8")
        after = [read_project(p) for p in projects]
        for a, b in zip(before, after):
            self.assertEqual(a["project"], b["project"])
            self.assertNotEqual(a["personal"]["revision"], b["personal"]["revision"])
        self.assertEqual(after[0]["personal"], after[1]["personal"])

    def test_no_unrequested_task_or_unmarked_fallback(self):
        invoke(self.root, *self.cmd, "--task", "ranking-demo", ok=False)
        path = self.project("legacy")
        rules = path / ".agent-context/rules/project-rules.md"
        rules.write_text("LEGACY-LOCAL-ONLY")
        data = invoke(self.root, *self.cmd, "--project", path)
        self.assertNotIn(b"LEGACY-LOCAL-ONLY", data)
        rules.write_text("<!-- agentport:project:start -->\nLEGACY-LOCAL-ONLY")
        invoke(self.root, *self.cmd, "--project", path, ok=False)

    def test_private_or_broken_inputs_emit_nothing(self):
        for text in [
            "unmarked",
            "",
            personal(""),
            personal("hello") * 2,
            personal("name" + "@example.invalid"),
            personal("abc").replace("01-01", "02-30"),
        ]:
            self.rules.write_text(text, encoding="utf-8")
            error = invoke(self.root, *self.cmd, ok=False)
            self.assertNotIn(b"DO-NOT-SHARE", error)
            self.assertNotIn(b"example.invalid", error)
        self.rules.rename(self.root / "rules.md")
        self.rules.symlink_to(self.root / "rules.md")
        invoke(self.root, *self.cmd, ok=False)

    def test_utf8_complete_output_only(self):
        cmd = ["context", "--public", self.public]
        md = invoke(self.root, *cmd)
        self.assertIn("中文", md.decode("utf-8"))
        self.assertEqual(md, invoke(self.root, *cmd, "--budget", len(md)))
        invoke(self.root, *cmd, "--budget", len(md) - 1, ok=False)

    def test_five_hosts_same_progress(self):
        root = self.project("alpha")
        versions = set()
        for host in ("chatgpt", "work", "codex", "claude", "hermes"):
            packet = json.loads(invoke(root, "pack", "--task", "ranking-demo", "--host", host))
            versions.add(packet["revision"])
            self.assertEqual("source" in packet, host not in {"work", "chatgpt"})
        self.assertEqual(len(versions), 1)

    def test_plain_folders_inherit_without_init(self):
        plain = self.root / "plain"
        plain.mkdir()
        (plain / "README.md").write_text("Do not share this", encoding="utf-8")
        args = [*self.cmd, "--project", plain]
        packet = json.loads(invoke(plain, *args))
        self.assertEqual(packet["personal"], json.loads(invoke(plain, *self.cmd))["personal"])
        self.assertIn("项目", packet["project"]["guidance"])
        self.assertNotIn("Do not share", str(packet))
        invoke(plain, *args, "--task", "sample", ok=False)
        self.assertEqual(["README.md"], [p.name for p in plain.iterdir()])
        invoke(plain, *self.cmd, "--project", self.root / "absent", ok=False)
