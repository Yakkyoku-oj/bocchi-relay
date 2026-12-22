"""Repository copies must be real files and reproducible without installing skills."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import shared_files as shared  # noqa: E402


def snapshot(root):
    return {f.relative_to(root): (f.read_bytes(), f.stat().st_mtime_ns)
            for f in root.rglob("*") if f.is_file()}


class SharedFilesTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "repo"
        self.outputs = shared.mapping()
        self.sources = set(self.outputs.values())
        files = set(self.outputs) | self.sources | {
            path.parents[1] / "SKILL.md" for path in self.outputs
        }
        for rel in files | {Path("scripts/shared_files.py"), Path("scripts/bocchi_config.py")}:
            dest = self.root / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / rel, dest)
        self.first = self.root / next(iter(self.outputs))
        self.last = self.root / list(self.outputs)[-1]

    def cli(self, *args, code=0):
        result = subprocess.run([sys.executable, "-B", "scripts/shared_files.py", *args],
                                cwd=self.root, capture_output=True)
        self.assertEqual(result.returncode, code, result.stderr + result.stdout)
        return json.loads(result.stdout)

    def test_check_and_regenerate_all(self):
        self.assertEqual((len(self.sources), len(self.outputs)), (6, 8))
        self.assertEqual(self.cli()["changed"], [])
        for source in self.sources:
            (self.root / source).write_bytes(b"revision\r\n" + source.name.encode())
        expected = [dest.as_posix() for dest in self.outputs]
        before = snapshot(self.root)
        self.assertEqual(self.cli(code=1)["changed"], expected)
        self.assertEqual(snapshot(self.root), before)
        self.assertEqual(self.cli("--apply")["changed"], expected)
        for dest, source in self.outputs.items():
            self.assertEqual((self.root / dest).read_bytes(), (self.root / source).read_bytes())
        after = snapshot(self.root)
        self.assertEqual(self.cli("--apply")["changed"], [])
        self.assertEqual(snapshot(self.root), after)
        self.first.unlink()
        self.assertEqual(self.cli("--apply")["changed"], [expected[0]])

    def test_retry_after_second_replace_fails(self):
        self.first.write_bytes(b"stale first")
        self.last.write_bytes(b"stale last")
        replace = shared.os.replace

        def fail_last(src, dst):
            if dst == self.last:
                raise OSError("busy")
            replace(src, dst)

        before = set(snapshot(self.root))
        with patch.object(shared.os, "replace", fail_last), self.assertRaises(OSError):
            shared.regenerate(self.root, True)
        self.assertEqual(set(snapshot(self.root)), before)
        self.assertEqual(self.last.read_bytes(), b"stale last")
        pending = [self.last.relative_to(self.root).as_posix()]
        self.assertEqual(self.cli(code=1)["changed"], pending)
        self.assertEqual(self.cli("--apply")["changed"], pending)
        self.assertEqual(self.cli()["changed"], [])

    def test_missing_final_source_prevents_all_writes(self):
        self.first.write_bytes(b"stale")
        (self.root / list(self.outputs.values())[-1]).unlink()
        before = snapshot(self.root)
        self.assertIn("error", self.cli("--apply", code=2))
        self.assertEqual(snapshot(self.root), before)

    def test_invalid_map_rejected_before_writes(self):
        self.first.write_bytes(b"stale")
        before = snapshot(self.root)
        for row in [shared.SHARED[0], ("rules/other.md", ("../escape",)),
                    ("rules/other.md", ((self.root.parent / "outside").as_posix(),)),
                    ("../elsewhere", ("skill",)),
                    (shared.SHARED[-1][0], (shared.EXECUTE,))]:
            with self.subTest(row=row), patch.object(shared, "SHARED", (*shared.SHARED, row)):
                with self.assertRaises(ValueError):
                    shared.regenerate(self.root, True)
                self.assertEqual(snapshot(self.root), before)

    def test_hard_link_is_not_an_output(self):
        self.first.write_bytes(b"stale")
        other = self.root / "unrelated"
        other.write_bytes(b"keep")
        self.last.unlink()
        self.last.hardlink_to(other)
        self.cli("--apply", code=2)
        self.assertEqual(other.read_bytes(), b"keep")
        self.assertEqual(self.first.read_bytes(), b"stale")

    def test_parent_link_is_not_traversed(self):
        self.first.write_bytes(b"stale")
        elsewhere = self.root.parent / "outside"
        self.last.parent.rename(elsewhere)
        if sys.platform == "win32":
            # Junctions exercise reparse-point protection without symlink privileges.
            import _winapi
            _winapi.CreateJunction(str(elsewhere), str(self.last.parent))
            self.addCleanup(self.last.parent.rmdir)
        else:
            self.last.parent.symlink_to(elsewhere, target_is_directory=True)
        outside = elsewhere / self.last.name
        outside.write_bytes(b"keep")
        self.cli("--apply", code=2)
        self.assertEqual(outside.read_bytes(), b"keep")
        self.assertEqual(self.first.read_bytes(), b"stale")
