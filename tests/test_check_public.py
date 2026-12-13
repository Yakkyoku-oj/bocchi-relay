import os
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

    def test_approved_notice_is_limited_to_this_license(self):
        notice = check_public.PUBLIC_NOTICE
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

    def test_allow_marker(self):
        self.assertEqual(self.rules(WIN_HOME + "  public-check: allow"), set())


if __name__ == "__main__":
    unittest.main()
