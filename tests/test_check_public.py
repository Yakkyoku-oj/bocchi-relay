from contextlib import redirect_stdout
import hashlib
import io
import json
import os
import re
import sys
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import check_public  # noqa: E402

# Synthetic values are assembled at runtime so this file itself stays clean.
WIN_HOME = "C:" + "\\" + "Users" + "\\" + "someone" + "\\" + ".codex"
UNIX_HOME = "/" + "home" + "/" + "someone/project"
MAIL = "someone" + "@" + "mail.test.org"


class CheckPublicTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        os.environ["BOCCHI_CONFIG"] = str(self.root / "missing.json")

    def tearDown(self):
        os.environ.pop("BOCCHI_CONFIG", None)
        self.tmp.cleanup()

    def rules(self, text, forbidden=()):
        (self.root / "f.md").write_text(text, encoding="utf-8")
        return {f["rule"] for f in check_public.scan(self.root, list(forbidden))}

    def test_detects_personal_paths_and_mail(self):
        self.assertIn("windows-user-path", self.rules(WIN_HOME))
        self.assertIn("unix-home-path", self.rules(UNIX_HOME))
        self.assertIn("email", self.rules(MAIL))

    def test_placeholders_and_relative_paths_pass(self):
        text = "<skill-dir>/scripts/x.py ~/.codex/skills /home/<name> noreply@example.com"
        self.assertEqual(self.rules(text), set())

    def test_forbidden_terms_from_config(self):
        self.assertEqual(self.rules("the SecretProject plan", ["secretproject"]), {"forbidden-term"})

    def approve(self, notice):
        approval = self.root / "rules/license-notice.sha256"
        approval.parent.mkdir(exist_ok=True)
        approval.write_bytes(hashlib.sha256(notice.encode()).hexdigest().encode() + b"\n")
        return approval

    def test_approved_notice_is_limited_to_this_license(self):
        notice = "Copyright (c) 2030 Sample-Owner"
        self.approve(notice)
        name = notice.split()[-1]
        path = self.root / "LICENSE"
        path.write_text("MIT License\n\n" + notice + "\n", encoding="utf-8")
        self.assertTrue(check_public.scan(self.root, [name]))
        with patch.object(check_public, "REPO_ROOT", self.root):
            self.assertEqual(check_public.scan(self.root, [name]), [])
            self.assertTrue(check_public.scan(self.root, [name], explicit=(name,)))
            lower = name.lower()
            self.assertTrue(check_public.scan(self.root, [name, lower], explicit=(lower,)))
            self.assertTrue(check_public.scan(self.root, ["Copyright"]))
            self.assertTrue(self.rules(notice, [name]))
            path.write_text("MIT License\n\n" + notice + " extra\n", encoding="utf-8")
            self.assertIn("LICENSE", {f["file"] for f in check_public.scan(self.root, [name])})

    def test_blank_lines_do_not_authorize_other_occurrences(self):
        name = "Sample-Owner"
        notice = f"Copyright (c) 2030 {name}"
        self.approve(notice)
        path = self.root / "LICENSE"
        with patch.object(check_public, "REPO_ROOT", self.root):
            for blanks in ("", "\n", "\n\n\n"):
                with self.subTest(blanks=blanks):
                    path.write_text(f"MIT License\n{blanks}{notice}\n{notice}\n{name}\n", encoding="utf-8")
                    first = 2 + len(blanks)
                    hits = check_public.scan(self.root, ["sample"])
                    self.assertEqual([hit["line"] for hit in hits], [first + 1, first + 2])
            path.write_text("MIT License\n" + notice, encoding="utf-8")
            # The same term in "Copyright" must not be hidden by the holder match.
            self.assertIn(("LICENSE", 2), [(h["file"], h["line"]) for h in check_public.scan(self.root, ["o"])])
            nested = self.root / "sub" / "LICENSE"
            nested.parent.mkdir()
            nested.write_bytes(path.read_bytes())
            self.assertEqual([h["file"] for h in check_public.scan(self.root, [name])], ["sub/LICENSE"])

    def test_modified_headers_are_not_approved(self):
        notice = "Copyright (c) 2030 Sample-Owner"
        self.approve(notice)
        with patch.object(check_public, "REPO_ROOT", self.root):
            for header in (" " + notice, notice + " ", notice + " extra", notice.lower(),
                           notice.replace("2030", "2031"), notice.replace("Owner", "Other"),
                           "different text\n" + notice, notice + " " + check_public.ALLOW_MARKER):
                with self.subTest(header=header):
                    (self.root / "LICENSE").write_text("MIT License\n" + header, encoding="utf-8")
                    self.assertTrue(check_public.scan(self.root, ["sample"]))

    def test_missing_and_invalid_approval_keep_scanning(self):
        notice = "Copyright (c) 2030 Sample-Owner"
        (self.root / "LICENSE").write_text("MIT License\n" + notice, encoding="utf-8")
        approval = self.approve(notice)
        valid = approval.read_bytes()
        approval.unlink()
        with patch.object(check_public, "REPO_ROOT", self.root):
            for invalid in (None, b"", b"\xff", valid + valid, valid + b"extra", b"0" * 64):
                with self.subTest(invalid=invalid):
                    if invalid is not None:
                        approval.write_bytes(invalid)
                    self.assertEqual(check_public.scan(self.root, ["sample"]), [
                        {"file": "LICENSE", "line": 2, "rule": "forbidden-term", "match": "sample"}
                    ])

    def test_cli_results_with_config_and_explicit_ban(self):
        notice = "Copyright (c) 2030 Sample-Owner"
        approval = self.approve(notice)
        (self.root / "LICENSE").write_text("MIT License\n\n\n" + notice, encoding="utf-8")
        config = {"public_check": {"forbidden": ["sample"]}}

        def run(*args):
            buffer = io.StringIO()
            with redirect_stdout(buffer):
                code = check_public.main(list(args))
            return code, json.loads(buffer.getvalue())

        with patch.object(check_public, "REPO_ROOT", self.root), patch.object(
                check_public, "load_config", return_value=config):
            self.assertEqual(run(), (0, {"root": "<repository>", "forbidden_terms": 1, "findings": []}))
            with tempfile.TemporaryDirectory() as other:
                (Path(other) / "LICENSE").write_bytes((self.root / "LICENSE").read_bytes())
                code, report = run("--root", other)
                self.assertEqual((code, report["root"]), (1, other))
                self.assertEqual(report["findings"][0]["line"], 4)
            code, report = run("--forbid", "Sample")
            self.assertEqual((code, report["forbidden_terms"]), (1, 2))
            self.assertEqual(report["findings"], [
                {"file": "LICENSE", "line": 4, "rule": "forbidden-term", "match": "Sample"}
            ])
            approval.write_bytes(b"invalid")
            self.assertEqual(run()[0], 1)
            approval.unlink()
            self.assertEqual(run()[0], 1)

    def test_builtin_rules_still_apply_to_approved_line(self):
        notice = "Copyright (c) 2030 Sample-Owner"
        self.approve(notice)
        (self.root / "LICENSE").write_text("MIT License\n" + notice, encoding="utf-8")
        with patch.object(check_public, "REPO_ROOT", self.root), patch.dict(
                check_public.BUILTIN_RULES, {"synthetic": re.compile("Sample")}):
            self.assertEqual([h["rule"] for h in check_public.scan(self.root, ["Sample"])], ["synthetic"])

    def test_distribution_approval_matches_the_notice(self):
        root = check_public.REPO_ROOT
        path = root / "LICENSE"
        lines = path.read_text(encoding="utf-8").splitlines()
        self.assertIsNotNone(check_public.approved_holder(root, path, lines))

    def test_allow_marker(self):
        self.assertEqual(self.rules(WIN_HOME + "  public-check: allow"), set())


if __name__ == "__main__":
    unittest.main()
