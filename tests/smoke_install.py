"""Exercise install.sh in disposable projects, with or without agy-codex 2.0."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = Path(".agents/plugins/codex-reviewer")


class InstallTests(unittest.TestCase):
    with_plugin = False

    def setUp(self):
        temp = TemporaryDirectory(prefix="novum install ")
        self.addCleanup(temp.cleanup)
        self.work = Path(temp.name)
        self.root = self.work / "research project"
        self.root.mkdir()
        for name in (".claude", "scripts", "config"):
            shutil.copytree(ROOT / name, self.root / name,
                            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        shutil.copy2(ROOT / "install.sh", self.root)
        home = self.work / "home"
        home.mkdir()
        self.env = dict(HOME=str(home), PATH=os.environ["PATH"], PYTHON=sys.executable,
                        LANG="C.UTF-8", WITH_DIAGRAMS="0", PYTHONUTF8="1",
                        PYTHONDONTWRITEBYTECODE="1", GIT_CONFIG_NOSYSTEM="1")
        self.bash = shutil.which("bash")
        self.assertIsNotNone(self.bash)

    def install(self, *args, status=0):
        result = subprocess.run(
            [self.bash, str(self.root / "install.sh"), *args], cwd=self.work,
            env=self.env, text=True, capture_output=True, timeout=60)
        self.assertEqual(result.returncode, status, result.stdout + result.stderr)
        return result

    def check_view(self):
        view = self.root / ".agents/skills"
        entries = {p.parent.name for p in (self.root / ".claude/skills").glob("*/SKILL.md")}
        self.assertGreaterEqual(len(entries), 17)
        self.assertEqual({p.parent.name for p in view.glob("*/SKILL.md")},
                         entries | {"research-auto", "research-autopilot"})
        paths = json.loads((self.root / ".agents/generated-files.json").read_text())
        for rel in paths:
            path = self.root / rel
            self.assertTrue(path.is_file(), rel)
            self.assertTrue(path.resolve().is_relative_to(self.root), rel)
        return {rel: (self.root / rel).read_bytes() for rel in paths}

    def test_repeat_install_and_run_example(self):
        self.install("--host", "antigravity")
        before = self.check_view()
        bundle = self.root / PLUGIN
        self.assertFalse(bundle.exists())
        local = self.root / ".tools/reviewer.json"
        self.assertTrue(local.is_file())
        local.write_text('{"custom": true}\n')
        for host in ("codex", "claude", "antigravity"):
            self.install("--host", host)
            self.assertEqual(json.loads(local.read_text()), {"custom": True})
            self.assertEqual(before.keys(), self.check_view().keys())
            self.assertFalse(bundle.exists())

        if self.with_plugin:
            self.assertIsNotNone(shutil.which("agy-codex-register"), "Install agy-codex 2.0 first")
            self.install("--host", "antigravity", "--with-agy-codex")
            metadata = json.loads((bundle / "plugin.json").read_text())
            self.assertEqual(metadata["name"], "codex-reviewer")
            self.assertEqual(metadata["version"].split(".")[0], "2")
            self.assertTrue((bundle / "rules/AGENTS.md").is_file())
            for skill in ("codex-review", "codex-debug", "codex-worktree"):
                self.assertTrue((bundle / "skills" / skill / "SKILL.md").is_file())
            sentinel = bundle / "local-note"
            sentinel.write_text("keep")
            self.install("--host", "antigravity", "--with-agy-codex")
            self.assertEqual(sentinel.read_text(), "keep")
            self.assertFalse((self.work / "home/.gemini").exists())
        after = self.check_view()
        self.assertEqual(set(before), set(after))
        for rel in before:
            self.assertEqual(before[rel], after[rel], rel)
        self.assertEqual(json.loads(local.read_text()), {"custom": True})

        checker = self.root / ".agents/skills/experiment-bridge/scripts/check_run_records.py"
        (self.work / "plan.csv").write_text("run_id\ncase1\n")
        for value, status in (("0", 0), ("invalid", 1)):
            (self.work / "runs.csv").write_text("run_id,status,score\ncase1,completed," + value + "\n")
            result = subprocess.run(
                [sys.executable, str(checker), "--planned", "plan.csv", "--observed",
                 "runs.csv", "--metric", "score"], env=self.env, cwd=self.work,
                text=True, capture_output=True, timeout=15)
            self.assertEqual(result.returncode, status, result.stderr + result.stdout)
            report = json.loads(result.stdout)
            self.assertEqual(report["passed"], status == 0)
            self.assertEqual(report["observed_runs"], 1)

    def test_missing_plugin_fails_before_project_changes(self):
        # Use a minimal search path even on machines with a global registrar.
        tools = self.work / "bin"
        tools.mkdir()
        (tools / "dirname").symlink_to(shutil.which("dirname"))
        self.env["PATH"] = str(tools)
        result = self.install("--host", "antigravity", "--with-agy-codex", status=1)
        self.assertIn("Install agy-codex first", result.stderr)
        for name in (".tools", ".venvs", ".aris", ".agents"):
            self.assertFalse((self.root / name).exists(), name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--with-plugin", action="store_true")
    mode.add_argument("--without-plugin", action="store_true")
    InstallTests.with_plugin = parser.parse_args().with_plugin
    unittest.main(argv=[sys.argv[0]], verbosity=2)
