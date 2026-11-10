# Git trust and ownership recovery

Read only after a trust/ownership preflight failure. The failed publishing path remains stopped until preflight passes.

3. When the failure is related to repository trust or ownership, report the exact repository path and execution identity from `whoami`. Check the active Git configuration with `git config --global --show-origin --get-all safe.directory` and make the execution identity, repository ownership, and permissions consistent where possible.
4. If the repository is intentionally trusted, register only its exact absolute path in the same user/configuration context that will run this workflow, then rerun the preflight. For example:

   ```sh
   git config --global --add safe.directory '<absolute-repository-path>'
   ```

   Never use `safe.directory '*'` as a workaround, and do not treat a repository-local config entry as a valid remediation for this protected Git setting.
5. Do not mix normal-user and Administrator Git operations, or interactive-user and automation-user contexts, without explicitly validating the resulting ownership and configuration. A failed preflight is a blocker, not a warning.
