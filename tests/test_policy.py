"""Regression tests for opt-in setup and the portable policy contract."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from test_personal_context import BASE, invoke, personal


class ContextPolicy(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name).resolve()
        self.public = self.root / "public"
        for name in ("instructions/README.md", "memory/MEMORY.md"):
            path = self.public / name
            path.parent.mkdir(parents=True)
            path.write_text(personal("Reviewed text"), encoding="utf-8")
        self.policy = self.public / "instructions/policy.json"
        self.example = invoke(self.root, "policy", "--example")
        self.check = ["policy", "--public", self.public]
        self.context = ["context", "--public", self.public, "--format", "json"]

    def test_strict_export_and_legacy_read_only(self):
        self.assertNotIn("policy", json.loads(invoke(self.root, *self.context))["personal"])
        invoke(self.root, *self.context, "--require-policy", ok=False)
        self.policy.write_bytes(self.example)
        policy = json.loads(invoke(self.root, *self.check))
        sibling = self.root / "knowledge"
        sibling.mkdir()
        self.assertEqual(policy, json.loads(invoke(sibling, "policy", "--public", "../public")))
        self.assertEqual(policy["schema"], "agentport/policy/1")
        self.assertEqual(policy["git"], dict.fromkeys(("commit", "branch", "push", "merge"), "explicit_request"))
        summary = invoke(self.root, *self.check, "--format", "markdown").decode().strip()
        entry = json.loads(invoke(self.root, *self.context, "--require-policy"))["personal"]
        self.assertEqual(entry["policy"], policy)
        self.assertIn(summary, entry["body"])
        self.assertNotIn("DO-NOT-SHARE", entry["body"])

    def test_closed_contract_for_all_sections(self):
        expected = json.loads(self.example)
        for area in ("git", "memory", "context", "project"):
            for key in expected[area]:
                for value in (None, True, "allow"):
                    with self.subTest(area=area, key=key, value=value):
                        data = json.loads(self.example)
                        if value is None:
                            data[area].pop(key)
                        else:
                            data[area][key] = value
                        self.policy.write_text(json.dumps(data))
                        invoke(self.root, *self.check, ok=False)

    def test_invalid_policy_cannot_silently_downgrade(self):
        for raw in (b"\xff", b"[]", b" " * 4097, self.example.replace(b"/1", b"/2"),
                    self.example.replace(b'"git":', b'"extra":true,"git":'),
                    self.example.replace(b'"push":', b'"push":"allow","push":')):
            self.policy.write_bytes(raw)
            invoke(self.root, *self.context, ok=False)

    def test_linked_policy_refused(self):
        for dest in ("missing", "exists"):
            link = self.public / dest
            if dest == "exists":
                link.write_bytes(self.example)
            self.policy.symlink_to(link)
            invoke(self.root, *self.check, ok=False)
            invoke(self.root, *self.context, ok=False)
            self.policy.unlink()

    def test_daily_rules_do_not_reenter_setup(self):
        base = BASE / "agent-entry"
        daily = (base / "instructions/agent-rules.md").read_text()
        self.assertNotIn("new-machine-agent-init.md", daily)
        self.assertNotIn("agent-rules.md", daily)
        self.assertIn("instructions/agent-rules.md", (base / "init/new-machine-agent-init.md").read_text())

    def test_plain_directory_stays_empty_until_explicit_setup(self):
        folder = self.root / "plain"
        folder.mkdir()
        self.policy.write_bytes(self.example)
        invoke(folder, *self.context, "--require-policy", "--project", folder)
        invoke(folder, *self.context, "--project", folder, "--task", "unknown", ok=False)
        invoke(folder, "init-project", ok=False)
        invoke(folder, "init-project", "--target", "", ok=False)
        link = self.root / "alias"
        link.symlink_to(folder, target_is_directory=True)
        invoke(folder, "init-project", "--target", link, ok=False)
        invoke(folder, "init-project", "--target", ".", "--dry-run")
        result = subprocess.run([sys.executable, "-B", BASE / "scripts/init_project.py"],
                                cwd=folder, capture_output=True)
        self.assertNotEqual(0, result.returncode)
        self.assertEqual([], list(folder.iterdir()))
        invoke(folder, "init-project", "--target", ".")
        self.assertTrue((folder / ".agent-context").is_dir())
