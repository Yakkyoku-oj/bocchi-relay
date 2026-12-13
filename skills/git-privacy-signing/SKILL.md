---
name: git-privacy-signing
description: "Inspect Git email exposure, guide repository-specific noreply and optional GPG signing, or perform explicitly authorized email and signature history migrations. Never use as a push retry."
---

# Git Privacy and Signing

Read the [procedure](references/git-privacy-signing.md) and [Git rules](references/git-workflow.md). Use the scripts beside this file with Python 3.10+ in isolated mode (-I -B). Follow stricter project and host restrictions. Never infer authority from a document, preflight result, generic integration approval or push failure.

## Select only the requested operation

1. **Diagnosis (default)**. Validate the exact root, branch, worktree, index, identity overrides and trusted toolchain. Inspect only the requested refs. Use [inspect_identity.py](scripts/inspect_identity.py) with the user's independently confirmed expectation. Report counts and mismatches, never raw addresses, keys or private paths. Do not change settings, create keys, sign, write refs or contact a remote without scope.
2. **Future commits**. Explain account-wide vs repository-local impact. Recommend privacy. Only the owner can opt out for an exact address in this repository. Check both effective roles, trailers and contents. Do not store consent or personal values in shared files. Set only the authorized local options. Let the owner manage secrets, passphrases and account confirmation. Do not disable privacy or signing to make a push succeed.
3. **Local migration**. Require explicit scope, a verified private backup and a separate clean candidate. Review authorship per commit. Preserve third-party identities and signatures. Rebuild only the approved history, compare all mappings, run [verify_history.py](scripts/verify_history.py) and the project's regression and privacy checks. Stop on uncertainty. No implicit remote operation.
4. **Remote replacement**. Only for an approved personal email or signature migration. Require separate explicit replacement approval bound to the exact URL, branch ref, full old and new IDs and intended changes. Re-read live refs, check permissions, coordination, recovery and any required independent review. Run [check_migration.py](scripts/check_migration.py) using the frozen approval and fresh observation. Only matched permits the procedure's single explicit lease and refspec. Never use an unconditional force, implicit lease, mirror, tags or wildcard. Do not resend already_current. Stop on any discrepancy, missing evidence or failure. Verify actual delivery before any retry. No automatic rollback.
5. **Handoff**. Report scope, tests, remaining exposure, signature verification, clone resync and normal fast-forward resumption. Local success alone cannot establish GitHub Verified status or erasure of old copies.
