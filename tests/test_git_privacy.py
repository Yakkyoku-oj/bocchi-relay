"""Local-only tests. Exclude user Git configuration and hooks."""
import json
import os
import shutil
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/git-privacy-signing"
PUBLIC = "42+demo@users.noreply.github.com"
PERSONAL = "demo@example.org"


class PrivacyTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.scripts = SKILL / "scripts"
        self.env = {k: v for k, v in os.environ.items()
                    if not k.upper().startswith(("GIT_", "BOCCHI_", "GPG", "GNUPG"))}
        self.env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
                        GIT_ALLOW_PROTOCOL="file", GIT_CONFIG_COUNT="1",
                        GIT_CONFIG_KEY_0="core.hooksPath", GIT_CONFIG_VALUE_0=str(self.root / "no-hooks"))
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "Demo")
        self.git("config", "user.email", PERSONAL)

    def git(self, *args, data=None):
        return subprocess.run(["git", *args], env=self.env, cwd=self.root,
                              capture_output=True, input=data, check=True).stdout.decode().strip()

    def cli(self, script, *args, ok=True, plan=None):
        params = ["--repo", ".", *args] if plan is None else []
        run = subprocess.run([sys.executable, "-I", "-B", self.scripts / script, *params],
                             input=None if plan is None else json.dumps(plan).encode(),
                             cwd=self.root, env=self.env, capture_output=True)
        self.assertEqual(run.returncode, 0 if ok else 2, run.stderr)
        self.assertFalse(run.stderr)
        self.assertNotIn(PERSONAL.encode(), run.stdout)
        return json.loads(run.stdout)

    def test_identity_requires_exact_choice(self):
        script = "inspect_identity.py"
        self.cli(script, "--allow-personal", ok=False)
        self.env["BOCCHI_EXPECTED_EMAIL"] = PERSONAL
        self.cli(script, ok=False)
        self.cli(script, "--allow-personal")
        self.git("config", "user.email", PUBLIC)
        self.env["BOCCHI_EXPECTED_EMAIL"] = PUBLIC
        self.cli(script)
        self.env["GIT_DIR"] = str(self.root / ".git")
        self.cli(script, ok=False)
        del self.env["GIT_DIR"]
        for role in ("GIT_AUTHOR_EMAIL", "GIT_COMMITTER_EMAIL"):
            self.env[role] = "other@example.org"
            self.cli(script, "--allow-personal", ok=False)
            del self.env[role]
        self.assertEqual(self.git("config", "user.email"), PUBLIC)

    def pair(self, source=PERSONAL, target=PUBLIC, sign=False):
        self.env.update(BOCCHI_OLD_EMAIL=source, BOCCHI_EXPECTED_EMAIL=target,
                        GIT_AUTHOR_DATE="2024-01-01T00:00:00+0900",
                        GIT_COMMITTER_DATE="2024-01-02T00:00:00+0900")
        tree = self.git("write-tree")
        def chain(mail, options):
            self.git("config", "user.email", mail)
            first = self.git("commit-tree", tree, *options, data=b"root\n")
            return self.git("commit-tree", tree, "-p", first, *options, data=b"result\n")
        old = chain(source, [])
        new = chain(target, ["-S"] if sign else [])
        return old, new

    def verify(self, old, new, *options, ok=True):
        return self.cli("verify_history.py", "--old", old, "--new", new, *options, ok=ok)

    def test_email_and_tamper(self):
        old, new = self.pair()
        self.assertEqual(self.verify(old, new)["changed_fields"], 4)
        self.verify(old, old, ok=False)
        self.verify(old[:8], new, ok=False)
        self.verify(old, new, "--signed", ok=False)
        altered = self.git("commit-tree", self.git("write-tree"), "-p", new+"^", data=b"changed\n")
        self.verify(old, altered, ok=False)
        self.verify(old, self.git("rev-parse", new+"^"), ok=False)
        old, new = self.pair(PUBLIC)
        self.assertEqual(self.verify(old, new)["changed_fields"], 0)

    def test_standalone_normal_skills_reject_rewritten_history(self):
        old, new = self.pair()
        self.git("update-ref", "refs/heads/main", new)
        for name in ("execute-implementation-bundle", "repo-changelog-publish"):
            with self.subTest(skill=name), tempfile.TemporaryDirectory() as isolated:
                installed = Path(isolated) / name
                shutil.copytree(ROOT / "skills" / name, installed)
                self.scripts = installed / "scripts"
                self.assertFalse((self.scripts / "check_migration.py").exists())
                self.assertIn("never force-pushes", (installed / "SKILL.md").read_text(encoding="utf-8"))
                result = self.cli("check_git_scope.py", "--branch", "main", "--remote-tip", old,
                                  "--approved", new, "--approved", self.git("rev-parse", new+"^"), ok=False)
                self.assertEqual(result["result"], "blocked")
                self.assertIn("merge-base", result["error"])
                self.assertEqual(self.git("rev-parse", "HEAD"), new)

    def test_migration_is_scoped_and_normal_push_resumes(self):
        old, new = self.pair()
        with tempfile.TemporaryDirectory() as directory:
            remote = str(Path(directory) / "remote.git")
            self.git("init", "--bare", "-q", "-b", "main", remote)
            self.git("remote", "add", "origin", remote)
            ref = "refs/heads/main"
            self.git("push", "origin", old+":"+ref, old+":refs/heads/keep")
            self.git("update-ref", ref, new)
            approval = dict(action="replace-email-signing-history", signed=False,
                            old=old, new=new, url=remote, ref=ref)
            plan = dict(repo=".", approval=approval, live=old, ref=ref)
            def gate(ok=False, **changes):
                return self.cli("check_migration.py", plan={**plan, **changes}, ok=ok)["result"]
            for invalid in (dict(action="integrate"), dict(old=old[:7]), dict(url="elsewhere"),
                            dict(new=old), dict(signed=True)):
                gate(approval={**approval, **invalid})
            gate(ref="refs/heads/keep")
            self.assertEqual(gate(True), "matched")
            lease = "--force-with-lease="+ref+":"+old
            self.git("push", "--no-follow-tags", lease, "origin", new+":"+ref)
            self.assertEqual(gate(True, live=new), "already_current")
            self.git("commit", "-q", "--allow-empty", "-m", "after migration")
            tip = self.git("rev-parse", "HEAD")
            self.git("push", "--no-follow-tags", "origin", tip+":"+ref)
            self.git("switch", "--detach", new)
            gate(live=tip)
            with self.assertRaises(subprocess.CalledProcessError):
                self.git("push", "--no-follow-tags", lease, "origin", new+":"+ref)
            self.assertEqual(self.git("ls-remote", "origin", ref).split()[0], tip)
            self.assertEqual(self.git("ls-remote", "origin", "refs/heads/keep").split()[0], old)

    def test_gpg_signed_history(self):
        bindir = Path(shutil.which("git")).resolve().parents[1] / "usr/bin"
        gpg = shutil.which("gpg") or str(bindir / "gpg.exe")
        if not Path(gpg).is_file():
            self.skipTest("GnuPG unavailable")
        home = self.root / "keys"
        home.mkdir(mode=0o700)
        self.env.update(GNUPGHOME=home.as_posix(), PATH=str(Path(gpg).parent)+os.pathsep+self.env["PATH"])
        cygpath = Path(gpg).with_name("cygpath.exe")
        if cygpath.is_file():
            self.env["GNUPGHOME"] = subprocess.check_output([cygpath, "-u", home], env=self.env,
                                                          text=True).strip()
        self.git("config", "gpg.program", Path(gpg).as_posix())
        self.addCleanup(subprocess.run, [str(Path(gpg).with_name("gpgconf"+Path(gpg).suffix)),
                                        "--kill", "gpg-agent"], env=self.env, capture_output=True)
        def run(*args):
            r = subprocess.run([gpg, "--batch", *args], env=self.env, capture_output=True, timeout=40)
            self.assertEqual(r.returncode, 0, r.stderr)
            return r.stdout
        run("--pinentry-mode", "loopback", "--passphrase", "", "--quick-generate-key",
            f"Demo <{PUBLIC}>", "ed25519", "sign", "1d")
        key = next(line.split(b":")[9].decode() for line in run("--with-colons", "--list-keys").splitlines()
                   if line.startswith(b"fpr:"))
        self.git("config", "user.signingkey", key)
        for source in (PERSONAL, PUBLIC):
            old, new = self.pair(source, sign=True)
            self.env["BOCCHI_SIGNER"] = key
            self.assertEqual(self.verify(old, new, "--signed")["verified_signatures"], 2)
            self.verify(old, new, ok=False)
            self.env["BOCCHI_SIGNER"] = "F"*40
            self.verify(old, new, "--signed", ok=False)
