"""Verify an isolated pair of full commit IDs. Never change refs or print identities."""
import argparse
import json
import os
import re
import subprocess
from pathlib import Path


def require(condition):
    if not condition:
        raise ValueError("incomplete or inconsistent evidence")


def git(repo, *args):
    return subprocess.run(
        ["git", "--no-replace-objects", "--no-optional-locks", "-C", repo, *args],
        capture_output=True, check=True, env={**os.environ, "GIT_NO_LAZY_FETCH": "1"}
    ).stdout


def parse(raw):
    header, body = raw.split(b"\n\n", 1)
    fields = header.split(b"\n")
    require(re.fullmatch(rb"tree [a-f0-9]{40,64}", fields[0]))
    i = 1
    parents = []
    while i < len(fields) and fields[i].startswith(b"parent "):
        parents.append(fields[i][7:])
        i += 1
    identities = []
    for role in (b"author", b"committer"):
        match = re.fullmatch(role + rb" ([^<>\n]+) <([^<>\s]+)> (\d+ [+-]\d{4})", fields[i])
        require(match)
        identities.append(match.groups())
        i += 1
    signature = fields[i:]
    if signature:
        # Unsupported headers, mixed formats and multiple signatures need manual review.
        require(signature[0] == b"gpgsig -----BEGIN PGP SIGNATURE-----")
        require(signature[-1] == b" -----END PGP SIGNATURE-----")
        require(all(line.startswith(b" ") for line in signature[1:]))
    return (fields[0], body), parents, identities, signature


def verify(repo, old, new, source, target, signer):
    require(not any(os.getenv(k) for k in ("GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR",
                                          "GIT_OBJECT_DIRECTORY", "GIT_INDEX_FILE", "GIT_GRAFT_FILE")))
    require(Path(os.fsdecode(git(repo, "rev-parse", "--show-toplevel").rstrip())).resolve() == repo)
    require(git(repo, "rev-parse", "--is-shallow-repository").strip() == b"false")
    length = 40 if git(repo, "rev-parse", "--show-object-format").strip() == b"sha1" else 64
    require(all(re.fullmatch(rb"[0-9a-f]+", x) and len(x) == length for x in (old, new)))
    require(re.fullmatch(rb"[^<>\s@]+@[^<>\s@]+", source))
    require(re.fullmatch(rb"[^<>\s@]+@[^<>\s@]+", target))
    require(source == target or target.endswith(b"@users.noreply.github.com"))
    for tip in {old, new}:
        require(git(repo, "cat-file", "-t", tip).strip() == b"commit")
    if signer:
        require(re.fullmatch(rb"[A-F0-9]{40}|[A-F0-9]{64}", signer))

    pairs = [(old, new)]
    mapping = {}
    seen = set()
    signed = changed = 0
    while pairs:
        before, after = pairs.pop()
        if before in mapping:
            require(mapping[before] == after)
            continue
        require(after not in seen)
        mapping[before] = after
        seen.add(after)
        first, parents, people, sig = parse(git(repo, "cat-file", "commit", before))
        last, incoming, actual, added = parse(git(repo, "cat-file", "commit", after))
        require(first == last and len(parents) == len(incoming))
        pairs.extend(zip(parents, incoming))
        for (name, email, date), current in zip(people, actual):
            expected = target if email == source else email
            require((name, expected, date) == current)
            changed += int(email != expected)
        # Only sign commits where BOTH participants have been confirmed as this user.
        mine = all(person[1] in (source, target) for person in people)
        if sig:
            require(before == after)
        if signer and mine:
            require(added)
            status = subprocess.run(["git", "--no-replace-objects", "-C", repo,
                                     "verify-commit", "--raw", after],
                                    check=True, capture_output=True).stderr
            valid = re.findall(rb"(?m)^\[GNUPG:\] VALIDSIG ([A-F0-9]+) ", status)
            require(valid == [signer])
            require(not re.search(rb"\] (?:REVKEYSIG|EXPKEYSIG|EXPSIG|BADSIG|ERRSIG) ", status))
            signed += 1
        else:
            require(sig == added)
    require(not signer or signed)
    return {"commits": len(mapping), "changed_fields": changed, "verified_signatures": signed}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", required=True, type=Path)
    parser.add_argument("--old", required=True)
    parser.add_argument("--new", required=True)
    parser.add_argument("--signed", action="store_true")
    args = parser.parse_args()
    try:
        source = os.environ.pop("BOCCHI_OLD_EMAIL", "").encode()
        target = os.environ.pop("BOCCHI_EXPECTED_EMAIL", "").encode()
        signer = os.environ.pop("BOCCHI_SIGNER", "").upper().encode()
        require(not args.signed or signer)
        result = verify(args.repo.resolve(), args.old.encode(), args.new.encode(),
                        source, target, signer if args.signed else None)
    except (ValueError, OSError, IndexError, subprocess.CalledProcessError):
        print(json.dumps({"history_matches": False}))
        return 2
    print(json.dumps({"history_matches": True, **result}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
