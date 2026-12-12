"""Cross-client, safety and compatibility checks. All writes use temporary projects."""

import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from audit_context import audit
from context_commands import HOSTS, pack, search, encode
from evolve_memory import classify_text, write_candidate
from handoff import FIELDS, parse, latest, record, read_entry
from init_project import copy_project_template


def example(task="alpha", goal="验证", day="2026-09-01"):
    header = f"## [{day}] handoff | {task}\n\n"
    values = [goal, "work", "checked", "tests/check.py", "pending", "recheck"]
    return header + "".join(f"- **{key}** {v}\n" for key, v in zip(FIELDS, values))


def cli(*args, text=""):
    return subprocess.run(
        [sys.executable, "-B", str(ROOT / "scripts/agentport.py"), *args],
        input=text,
        capture_output=True,
        text=True,
    )


class Continuity(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        copy_project_template(self.root)
        self.log = self.root / ".agent-context/logs/LOG.md"
        self.entry = parse(example().splitlines(), "alpha")
        self.layout = "project"

    def save(self, base="new", entry=None, write=True):
        return record(self.root, self.layout, entry or self.entry, base, write)

    def test_review_unchanged_and_changed_on_same_day(self):
        prior = self.save()["revision"]
        args = (self.root, "project", "alpha", "work", "json", 4096)
        report = json.loads(pack(*args, prior=prior))
        self.assertEqual("match", report["review"]["handoff"])
        self.save(prior, parse(example(goal="第二次更新").splitlines(), "alpha"))
        current = json.loads(pack(*args, prior=prior))
        self.assertEqual("changed", current["review"]["handoff"])
        self.assertEqual(report["age_days"], current["age_days"])
        self.assertFalse(current["review"]["git_authorized_by_record"])

    def test_heads_cannot_imply_client_status(self):
        self.save()
        with patch("context_commands.checkout_head", return_value="b" * 40):
            for expected, remote, local_result, remote_result in (
                ("b"*40, "a"*40, "match", "different"),
                ("a"*40, "a"*40, "different", "match"),
                ("a"*40, None, "different", "unknown"),
            ):
                raw = pack(self.root, "project", "alpha", "chatgpt", "json", 4096,
                           expected=expected, remote=remote)
                self.assertNotIn(expected, raw)
                result = json.loads(raw)["review"]
                self.assertEqual(local_result, result["local_head"])
                self.assertEqual(remote_result, result["supplied_remote_head"])
                self.assertEqual("unknown", result["host_loaded"])
                self.assertFalse(result["git_authorized_by_record"])

    def test_unknown_and_legacy_are_distinct(self):
        self.save()
        before = self.log.read_bytes()
        for host in HOSTS:
            args = (self.root, "project", "alpha", host, "json", 4096)
            legacy, modern = json.loads(pack(*args)), json.loads(pack(*args, review=True))
            self.assertNotIn("review", legacy)
            state = modern.pop("review")
            self.assertEqual(legacy, modern)
            self.assertEqual("unknown", state["handoff"])
            self.assertEqual("unknown", state["local_head"])
            self.assertFalse(state["git_authorized_by_record"])
        self.assertEqual(before, self.log.read_bytes())

    def test_invalid_evidence_is_not_printed(self):
        self.save()
        for options in (["--prior", "bad-secret-value"], ["--remote-head", "a"*40],
                        ["--expected-head", "f"*40, "--remote-head", "2"*64],
                        ["--review", "--format", "markdown"]):
            result = cli("pack", "--target", str(self.root), "--task", "alpha",
                         "--host", "work", *options)
            self.assertNotEqual(0, result.returncode)
            self.assertFalse(result.stdout)
            self.assertNotIn("bad-secret-value", result.stderr)

    def test_missing_git_and_linked_project(self):
        self.save()
        raw = pack(self.root, "project", "alpha", "work", "json", 4096,
                   expected="a"*40, remote="a"*40)
        self.assertEqual("unknown", json.loads(raw)["review"]["local_head"])
        link = self.root / "alias"
        link.symlink_to(self.root, target_is_directory=True)
        result = cli("pack", "--target", str(link), "--task", "alpha", "--host", "work", "--review")
        self.assertNotEqual(0, result.returncode)
        self.assertFalse(result.stdout)

    def test_preview_idempotency_and_conflict(self):
        initial = self.log.read_bytes()
        self.assertEqual("preview", self.save(write=False)["status"])
        self.assertEqual(initial, self.log.read_bytes())
        result = self.save()
        self.assertEqual("appended", result["status"])
        self.assertEqual("unchanged", self.save(result["revision"])["status"])
        newer = parse(example(goal="新版").splitlines(), "alpha")
        self.save(result["revision"], newer)
        before = self.log.read_bytes()
        with self.assertRaises(ValueError):
            self.save(result["revision"])
        self.assertEqual(before, self.log.read_bytes())
        self.assertEqual("新版", read_entry(self.root, self.layout, "alpha").values[0])

    def test_invalid_late_record_cannot_replay(self):
        for broken in [
            example()[:-9],
            example(day="2025-02-29"),
            example(goal=""),
            example(goal="x" * 241),
            example() + "extra\n",
            example(day="bad"),
        ]:
            with self.subTest(broken=broken), self.assertRaises(ValueError):
                latest((example() + broken).splitlines(), "alpha")

    def test_similar_names_and_examples(self):
        text = example() + example("alpha-2") + "~~~markdown\n" + example(goal="fake") + "~~~\n"
        self.assertEqual(self.entry.revision, latest(text.splitlines(), "alpha").revision)
        self.assertIsNone(latest(text.splitlines(), "alph"))
        for name in ["../alpha", "", "a" * 65, "Bad"]:
            with self.assertRaises(ValueError):
                latest([], name)

    def test_rejects_unsuitable_payloads(self):
        for value in [
            "~/notes",
            "/home/alice/report",
            "a\u202eb",
            "Authorization" + ": Bearer " + "a" * 12,
        ]:
            with self.assertRaises(ValueError):
                parse(example(goal=value).splitlines(), "alpha")

    def test_no_backdating(self):
        result = self.save()
        old = parse(example(day="2025-01-01").splitlines(), "alpha")
        with self.assertRaises(ValueError):
            self.save(result["revision"], old)

    def test_hosts_agree_and_budget_is_enforced(self):
        self.save()
        for host in HOSTS:
            args = self.root, self.layout, "alpha", host
            text = pack(*args, "json", 2048)
            data = json.loads(text)
            self.assertEqual(self.entry.revision, data["revision"])
            self.assertEqual("source" in data, host not in {"chatgpt", "work"})
            self.assertEqual(pack(*args, "markdown", 2048), example())
            self.assertNotIn(str(self.root), text)
            with self.assertRaises(ValueError):
                pack(*args, "json", len(text.encode()) - 1)

    def test_cli_roundtrip_and_knowledge_layout(self):
        (self.root / "log.md").write_text("# Notes\n", encoding="utf-8")
        common = ["--target", str(self.root), "--layout", "knowledge", "--task", "alpha"]
        saved = cli("record", *common, "--file", "-", "--base", "new", "--write", text=example())
        self.assertEqual(0, saved.returncode, saved.stderr)
        packet = cli("pack", *common, "--format", "markdown", "--host", "chatgpt")
        self.assertEqual(example(), packet.stdout)
        error = cli("record", *common, "--file", "-", "--write", text=example())
        self.assertNotEqual(0, error.returncode)
        self.assertNotIn("Traceback", error.stderr)
        self.assertNotIn("alpha", self.log.read_text())

    def test_search_is_scoped_ranked_and_bounded(self):
        other = self.root / "next"
        copy_project_template(other)
        (other / ".agent-context/memory/PROJECT_MEMORY.md").write_text(
            "red blue\nred\n", encoding="utf-8"
        )
        (other / ".agent-context/private/never.md").write_text("red blue hidden")
        (other / ".agent-context/logs/LOG.md").write_text("red blue hidden")
        hits = search([self.root, other, other], "auto", "red blue", 2)
        self.assertEqual(2, hits["hits"][0]["project"])
        self.assertEqual(2, hits["hits"][0]["score"])
        self.assertNotIn("hidden", str(hits))
        self.assertLessEqual(len(encode(hits, 300).encode()), 300)
        with self.assertRaises(ValueError):
            encode(hits, 40)

    def test_cli_private_data_never_persisted_or_echoed(self):
        sample = "a" * 20
        for text in ["", "api_" + "key = " + sample, '{"access_' + 'token":"' + sample + '"}']:
            outcome = cli("route", "--text", text, "--write", "--root", str(self.root))
            self.assertNotEqual(0, outcome.returncode)
            self.assertNotIn(sample, outcome.stderr + outcome.stdout)
            self.assertFalse((self.root / ".agent-context/inbox").exists())
        with self.assertRaises(ValueError):
            write_candidate(self.root, text, classify_text("project rule"))

    def test_review_candidates_are_unique(self):
        text = "project rule"
        first = write_candidate(self.root, text, classify_text(text))
        second = write_candidate(self.root, text, classify_text(text))
        self.assertNotEqual(first, second)
        self.assertEqual(first.read_text(), second.read_text())

    def test_symlinks_and_private_preclusion(self):
        folder = self.root / ".agent-context"
        (folder / "inbox").symlink_to(self.root, target_is_directory=True)
        with self.assertRaises(ValueError):
            write_candidate(self.root, "rule", classify_text("rule"))
        self.log.rename(self.root / "original.md")
        self.log.symlink_to(self.root / "original.md")
        self.assertFalse(audit(self.root)["ok"])
        with self.assertRaises(ValueError):
            self.save()
        with self.assertRaises(ValueError):
            copy_project_template(self.root, force=True)

    def test_audit_omits_private_and_scans_dotenv(self):
        sample = "api_" + "key = " + "b" * 12
        (self.root / ".agent-context/private/hidden.md").write_text(sample)
        (self.root / ".env.local").write_text(sample)
        issues = audit(self.root)["issues"]
        self.assertEqual(["[private path]"], [i["path"] for i in issues])
        self.assertEqual(["possible_secret"], [i["kind"] for i in issues])
        self.assertNotIn(sample, str(issues))

    def test_untrusted_stage_and_workspace_paths(self):
        for value in ["see /home/user/secret", "see ~/local.md", "data\u202e"]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                write_candidate(self.root, value, classify_text(value))
        self.assertFalse((self.root / ".agent-context/inbox").exists())

    @unittest.skipIf(sys.platform == "win32", "Writing needs POSIX file locking")
    def test_concurrent_bases(self):
        cmd = [
            sys.executable,
            "-B",
            str(ROOT / "scripts/agentport.py"),
            "record",
            "--target",
            str(self.root),
            "--task",
            "alpha",
            "--file",
            "-",
            "--write",
            "--base",
            "new",
        ]
        writers = [
            subprocess.Popen(
                cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
            )
            for i in range(2)
        ]
        for i, writer in enumerate(writers):
            writer.stdin.write(example(goal=str(i)))
            writer.stdin.close()
            writer.stdin = None
        for writer in writers:
            writer.communicate(timeout=15)
        self.assertEqual([0, 2], sorted(p.returncode for p in writers))
        self.assertEqual(1, self.log.read_text().count("handoff | alpha"))

    def test_full_template_round_trip(self):
        source = (self.root / "CHATGPT.md").read_text().split("```markdown\n")[1].split("```")[0]
        value = source.replace("YYYY-MM-DD", "2026-01-01")
        self.assertEqual(parse(value.splitlines(), "task-slug").markdown(), value.strip())

    def test_single_task_and_ambiguous_resume(self):
        text = example() + example(goal="latest") + "## Example\n~~~md\n" + example("other") + "~~~\n"
        self.assertEqual("latest", latest(text.splitlines(), None).values[0])
        self.assertIsNone(latest(["nothing"], None))
        with self.assertRaises(ValueError):
            latest((text + example("other")).splitlines(), None)
        with self.assertRaises(ValueError):
            latest((text + example(day="invalid")).splitlines(), None)
        self.save()
        value = cli("pack", "--target", str(self.root), "--only-task", "--host", "chatgpt")
        self.assertEqual("alpha", json.loads(value.stdout)["task"])

    def test_block_private_markers_without_echo(self):
        samples = [
            "somebody" + "@example.invalid",
            "138" + "0000" + "0000",
            "10." + "0.0.7",
            "file:" + "///local/doc",
            "https://example.invalid/?sig" + "=demo",
            "％２ＦＵｓｅｒｓ％２Ｆexample",
            "密码" + "：示例",
            "１" * 18,
            "姓名" + "：示例",
        ]
        for value in samples:
            self.assertFalse(classify_text(value).safe_to_sync)
            with self.assertRaises(ValueError):
                parse(example(goal=value).splitlines(), "alpha")
            result = cli(
                "record",
                "--target",
                str(self.root),
                "--task",
                "alpha",
                "--file",
                "-",
                "--base",
                "new",
                "--write",
                text=example(goal=value),
            )
            self.assertNotEqual(0, result.returncode)
            self.assertNotIn(value, result.stderr + result.stdout)
        self.assertNotIn("handoff |", self.log.read_text())

    def test_no_private_search_excerpt(self):
        path = self.root / ".agent-context/memory/PROJECT_MEMORY.md"
        path.write_text("searchme hello" + "@example.invalid\nsearchme ok")
        result = search([self.root], "project", "searchme", 10)
        self.assertEqual(["searchme ok"], [h["excerpt"] for h in result["hits"]])
