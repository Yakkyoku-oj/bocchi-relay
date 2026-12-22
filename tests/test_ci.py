"""Test the push workflow's commands with isolated inputs and no network access."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = (ROOT / ".github/workflows/regression.yml").read_text(encoding="utf-8")
COMMANDS = (
    "python -B -m unittest discover -s tests",
    "python -B scripts/check_public.py",
)


class RegressionWorkflowTest(unittest.TestCase):
    def test_push_contract(self):
        settings = json.loads((ROOT / "documents/issues/governance.json").read_bytes())
        self.assertEqual(settings["regression"], list(COMMANDS))
        self.assertIn("\n'on': push\n", WORKFLOW)
        self.assertIn("\npermissions:\n  contents: read\n", WORKFLOW)
        self.assertIn("\n  BOCCHI_CONFIG: /dev/null\n", WORKFLOW)
        self.assertNotRegex(WORKFLOW, r"continue-on-error:|needs:|secrets\.|:\s*write\b")
        jobs = re.split(r"^  (?:tests|public-check):$", WORKFLOW, flags=re.M)
        self.assertEqual(len(jobs), 3)
        for job, command in zip(jobs[1:], COMMANDS):
            self.assertIn("persist-credentials: false", job)
            self.assertRegex(job, r"actions/checkout@[a-f0-9]{40}\b")
            self.assertRegex(job, r"actions/setup-python@[a-f0-9]{40}\b")
            self.assertEqual(re.findall(r"^\s*run: (.+)$", job, re.M), [command + " > /dev/null 2>&1"])

    def test_exit_codes_and_private_output(self):
        # Execute only the two literal commands above, never arbitrary workflow text.
        bash = "bash"
        if sys.platform == "win32":
            git_bash = Path(shutil.which("git")).parents[1] / "bin/bash.exe"
            if git_bash.is_file():
                bash = str(git_bash)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "tests").mkdir()
            (root / "scripts").mkdir()
            for name in ("bocchi_config.py", "check_public.py"):
                shutil.copyfile(ROOT / "scripts" / name, root / "scripts" / name)
            env = dict(os.environ, BOCCHI_CONFIG=os.devnull, GIT_CONFIG_NOSYSTEM="1",
                       GIT_CONFIG_GLOBAL=os.devnull, GIT_CEILING_DIRECTORIES=tmp)
            env.pop("BASH_ENV", None)
            env["PATH"] = str(Path(sys.executable).parent) + os.pathsep + env["PATH"]
            for fail_tests, finding, unreadable, path_finding in (
                (False, False, False, False), (True, False, False, False),
                (False, True, False, False), (True, True, False, False),
                (False, False, True, False), (False, True, True, False),
                (False, False, False, True), (False, False, True, True),
            ):
                with self.subTest(fail_tests=fail_tests, finding=finding, unreadable=unreadable,
                                  path_finding=path_finding):
                    (root / "tests/test_sample.py").write_text(
                        "import unittest\nprint('synthetic-output')\n"
                        "class Sample(unittest.TestCase):\n"
                        f"    def test_sample(self): self.assertFalse({fail_tests}, 'synthetic-error')\n",
                        encoding="utf-8")
                    value = "synthetic" + "@" + "mail.test.invalid" if finding else "clean"
                    (root / "sample.txt").write_text(value, encoding="utf-8")
                    filename = "sample" + "@" + "mail.test.invalid" if path_finding else "encoding.txt"
                    sample = root / filename
                    sample.write_bytes(b"\xff" if unreadable else b"clean")
                    public_exit = 1 if finding or path_finding else 2 if unreadable else 0
                    for command, expected in zip(COMMANDS, (fail_tests, public_exit)):
                        step = command + " > /dev/null 2>&1"
                        self.assertIn("run: " + step + "\n", WORKFLOW)
                        result = subprocess.run(
                            [bash, "--noprofile", "--norc", "-eo", "pipefail", "-c", step],
                            cwd=root, env=env, capture_output=True)
                        self.assertEqual(result.returncode, int(expected), command)
                        self.assertEqual((result.stdout, result.stderr), (b"", b""))
                    sample.unlink()
