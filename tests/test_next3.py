# -*- coding: utf-8 -*-
"""next3 test suite - standard library only."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from next3 import brief, cli, gitio, i18n, scan  # noqa: E402


def run(cmd, cwd):
    return subprocess.run(cmd, cwd=cwd, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, check=True)


class Next3Tests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="next3-test-")
        self.root = os.path.join(self.tmp, "demo")
        os.makedirs(os.path.join(self.root, "tests"))
        self.write("README.md", "# demo\n\n- [ ] ship it\n")
        self.write("app.py", "def add(a, b):\n    return a + b\n# TODO: handle None\n")
        self.write("tests/test_app.py", "import unittest\n")
        run(["git", "init", "-q"], self.root)
        run(["git", "config", "user.email", "t@example.com"], self.root)
        run(["git", "config", "user.name", "T"], self.root)
        run(["git", "add", "."], self.root)
        run(["git", "commit", "-q", "-m", "first"], self.root)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def write(self, rel, text):
        path = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        return path

    def test_git_snapshot(self):
        snap = gitio.snapshot(self.root)
        self.assertIsNotNone(snap)
        self.assertTrue(snap["last_commit"]["short"])
        self.assertEqual(snap["dirty"], [])

    def test_dirty_change_ranks_commit_first(self):
        self.write("app.py", "x = 1\n# TODO: fix\n")
        data = brief.build(self.root)
        self.assertEqual(len(data["git"]["dirty"]), 1)
        self.assertEqual(data["next_steps"][0]["key"], "step_commit")

    def test_todo_and_checklist_detected(self):
        found = scan.scan(self.root)
        self.assertEqual(found["todo_counts"].get("TODO"), 1)
        self.assertEqual(len(found["checklist"]), 1)

    def test_env_and_keys_never_read(self):
        self.write(".env", "TODO: SUPERSECRET=abc\n")
        self.write("id_rsa", "# TODO: private\n")
        self.write("server.pem", "# TODO: pem\n")
        found = scan.scan(self.root)
        paths = [todo["path"] for todo in found["todos"]]
        self.assertNotIn(".env", paths)
        self.assertNotIn("id_rsa", paths)
        self.assertNotIn("server.pem", paths)

    def test_budget_warning_at_80(self):
        self.write("next3.json", json.dumps({"budget": {"amount": 100, "spent": 90}}))
        data = brief.build(self.root)
        self.assertEqual(data["budget"]["amount"], 100.0)
        keys = [step["key"] for step in data["next_steps"]]
        self.assertIn("step_budget", keys)
        self.assertEqual(keys[0], "step_budget")

    def test_budget_flat_keys(self):
        self.write("next3.json", json.dumps({"budget_usd": 50, "spent_usd": 10}))
        data = brief.build(self.root)
        self.assertEqual(data["budget"]["amount"], 50.0)
        self.assertEqual(data["budget"]["spent"], 10.0)

    def test_init_and_budget_add(self):
        self.assertEqual(cli.main(["init", self.root]), 0)
        self.assertTrue(os.path.isfile(os.path.join(self.root, "next3.json")))
        self.assertEqual(cli.main(["init", self.root]), 0)
        self.assertEqual(cli.main(["budget", "add", "25", "--path", self.root]), 0)
        self.assertEqual(brief.load_budget(self.root)["spent"], 25.0)

    def test_non_git_dir(self):
        plain = os.path.join(self.tmp, "plain")
        os.makedirs(plain)
        with open(os.path.join(plain, "a.txt"), "w") as fh:
            fh.write("TODO: x\n")
        data = brief.build(plain)
        self.assertIsNone(data["git"])
        self.assertTrue(data["next_steps"])

    def test_lang_parity(self):
        self.assertEqual(set(i18n.STRINGS["ar"]), set(i18n.STRINGS["en"]))

    def test_cli_json(self):
        out = subprocess.run(
            [sys.executable, "-m", "next3", "brief", self.root, "--json", "--lang", "ar"],
            cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True,
        ).stdout.decode("utf-8")
        data = json.loads(out)
        self.assertEqual(data["tool"], "next3")
        self.assertIn("next_steps", data)

    def test_render_contains_no_file_contents(self):
        data = brief.build(self.root)
        text = cli.render(data, "ar")
        self.assertIn("الخطوات الثلاث التالية", text)
        self.assertNotIn("def add", text)


if __name__ == "__main__":
    unittest.main()
