from contextlib import redirect_stdout
import hashlib
import io
import json
import os
import re
import stat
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
        config = patch.object(check_public, "load_config", return_value={})
        config.start()
        self.addCleanup(config.stop)

    def tearDown(self):
        self.tmp.cleanup()

    def run_cli(self, *args):
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            code = check_public.main(["--root", str(self.root), *args])
        return code, json.loads(buffer.getvalue())

    def test_coverage_and_exit_precedence(self):
        (self.root / "empty.txt").touch()
        (self.root / "clean.txt").write_text("日本語", encoding="utf-8")
        (self.root / "image.png").write_bytes(b"\x89PNG\r\n\x1a\n...")
        code, report = self.run_cli()
        self.assertEqual(code, 0)
        self.assertEqual(report["coverage"], dict(total=3, checked=2, excluded=1, failed=0))
        self.assertEqual(report["diagnostics"], [{"candidate": 3, "reason": "image"}])
        (self.root / "legacy.txt").write_bytes("日本語".encode("cp932"))
        (self.root / "other.bin").write_bytes(b"a\0b")
        code, report = self.run_cli()
        self.assertEqual((code, report["findings"]), (2, []))
        self.assertEqual(report["coverage"], dict(total=5, checked=2, excluded=1, failed=2))
        self.assertNotIn("legacy.txt", json.dumps(report["diagnostics"]))
        (self.root / "text.jpg").write_text(MAIL, encoding="utf-8")
        code, report = self.run_cli()
        self.assertEqual((code, report["findings"][0]["rule"]), (1, "email"))
        self.assertEqual(report["coverage"], dict(total=6, checked=3, excluded=1, failed=2))

    def test_missing_and_read_error_are_reported_without_details(self):
        for exc, reason in [(PermissionError("sensitive"), "unreadable"),
                            (FileNotFoundError("sensitive"), "missing")]:
            with self.subTest(reason=reason), patch.object(
                    check_public, "candidate_files", return_value=[self.root / "private.txt"]), patch.object(
                    check_public, "read_candidate", side_effect=exc):
                code, report = self.run_cli()
                self.assertEqual(code, 2)
                self.assertEqual(report["coverage"], dict(total=1, checked=0, excluded=0, failed=1))
                self.assertEqual(report["diagnostics"], [{"candidate": 1, "reason": reason}])
                self.assertNotIn("sensitive", json.dumps(report))

    def test_enumeration_failure_is_not_an_empty_success(self):
        with patch.object(check_public, "candidate_files", side_effect=PermissionError("private")):
            code, report = self.run_cli()
        self.assertEqual(code, 2)
        self.assertFalse(report["enumeration_complete"])
        self.assertEqual(report["diagnostics"], [{"reason": "enumeration"}])
        self.assertEqual(report["coverage"]["total"], 0)

    def test_linked_parent_is_not_followed(self):
        with tempfile.TemporaryDirectory() as other:
            (Path(other) / "sample").write_text(MAIL, encoding="utf-8")
            try:
                (self.root / "linked").symlink_to(other, target_is_directory=True)
            except OSError:
                # Windows may require elevated rights to create a directory link.
                with patch.object(Path, "lstat", return_value=os.stat_result((stat.S_IFLNK,) + (0,) * 9)), \
                        patch.object(Path, "read_bytes", side_effect=AssertionError("followed link")):
                    with self.assertRaisesRegex(OSError, "linked path"):
                        check_public.read_candidate(self.root, self.root / "linked/sample")
                return
            with patch.object(check_public, "candidate_files", return_value=[self.root / "linked/sample"]):
                code, report = self.run_cli()
            self.assertEqual((code, report["findings"], report["coverage"]["failed"]), (2, [], 1))

    def rules(self, text, forbidden=()):
        (self.root / "f.md").write_text(text, encoding="utf-8")
        return {f["rule"] for f in check_public.scan(self.root, list(forbidden))}

    def test_detects_personal_paths_and_mail(self):
        self.assertIn("windows-user-path", self.rules(WIN_HOME))
        self.assertIn("unix-home-path", self.rules(UNIX_HOME))
        self.assertIn("email", self.rules(MAIL))

    def test_path_findings_survive_excluded_and_unreadable_contents(self):
        parent = self.root / MAIL
        parent.mkdir()
        for filename, data, outcome in [
                ("Private.txt", b"clean", "checked"), ("Private.md", b"", "checked"),
                ("Private.png", b"\x89PNG\r\n\x1a\n...", "excluded"),
                ("Private.bin", b"\xff", "failed")]:
            with self.subTest(outcome=outcome, name=filename):
                path = parent / filename
                path.write_bytes(data)
                code, report = self.run_cli("--forbid", "private")
                self.assertEqual(code, 1)
                self.assertEqual(report["coverage"][outcome], 1)
                self.assertEqual(report["coverage"]["total"], 1)
                self.assertEqual([f["rule"] for f in report["findings"]],
                                 ["email-in-path", "forbidden-term-in-path"])
                for hit in report["findings"]:
                    self.assertEqual((hit["line"], hit["file"], hit["match"]),
                                     (0, "<candidate:1>", "<redacted>"))
                self.assertNotIn(MAIL, json.dumps(report))
                self.assertNotIn(filename, json.dumps(report))
                path.unlink()

    def test_filename_only_and_multiple_matches_with_content(self):
        name = MAIL + ".txt"
        path = self.root / name
        path.write_text(check_public.ALLOW_MARKER + "\n" + UNIX_HOME, encoding="utf-8")
        with patch.object(check_public, "load_config", return_value={"public_check": {"forbidden": ["someone"]}}):
            code, report = self.run_cli("--forbid", "test.org")
        self.assertEqual(code, 1)
        hits = report["findings"]
        self.assertEqual([h["line"] for h in hits], [0, 0, 0, 2, 2])
        self.assertEqual({h["file"] for h in hits}, {"<candidate:1>"})
        self.assertNotIn(MAIL, json.dumps(report))
        with patch.object(check_public, "read_candidate", side_effect=PermissionError()):
            code, report = self.run_cli()
        self.assertEqual((code, report["coverage"]["failed"]), (1, 1))
        self.assertEqual([h["rule"] for h in report["findings"]], ["email-in-path"])

    def test_path_allowlist_requires_an_exact_domain(self):
        for domain in ("example.com", "example.NET", "example.org", "users.noreply.github.com"):
            path = self.root / ("user" + "@" + domain)
            path.touch()
            self.assertEqual(self.run_cli()[0], 0)
            self.assertEqual(self.run_cli("--forbid", "user")[0], 1)
            path = path.rename(path.with_suffix(path.suffix + ".extra"))
            self.assertEqual(self.run_cli()[0], 1)
            path.unlink()

    def test_path_rules_do_not_inherit_license_exception(self):
        notice = "Copyright (c) 2030 LICENSE"
        self.approve(notice)
        (self.root / "LICENSE").write_text("MIT License\n" + notice, encoding="utf-8")
        with patch.object(check_public, "REPO_ROOT", self.root):
            hits = check_public.scan(self.root, ["LICENSE"])
        self.assertEqual([hit for hit in hits if hit["file"] == "<candidate:1>" and hit["line"] == 0],
                         [{"file": "<candidate:1>", "line": 0, "rule": "forbidden-term-in-path",
                           "match": "<redacted>"}])
        self.assertFalse(any(h["line"] == 2 for h in hits))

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
            code, report = run()
            self.assertEqual((code, report["root"], report["forbidden_terms"], report["findings"]),
                             (0, "<repository>", 1, []))
            self.assertTrue(report["enumeration_complete"])
            self.assertEqual(report["coverage"], dict(total=2, checked=2, excluded=0, failed=0))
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
