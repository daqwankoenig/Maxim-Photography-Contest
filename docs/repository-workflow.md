# Repository workflow

How changes land in this repository, so the record stays trustworthy over time.

1. **Branch** — every change starts on a short-lived branch (`docs/...`, `research/...`, `fix/...`), never directly on `main`.
2. **Pull request** — open a PR into `main` describing what changed, the sources, the date/time checked (America/New_York), and the confidence grade of new claims.
3. **Checks before merge** — review the PR diff and changed-file list; confirm evidence grades, privacy exclusions (no private personal data), append-only corrections, and working relative links. CI/check runs are reviewed when present.
4. **Merge** — squash-merge approved PRs into `main` so each research update is one readable commit.
5. **Verify** — after merging, read `main` back and confirm the change is live.
6. **Corrections** — never rewrite history. A correction is a new PR that supersedes the old claim and says what it replaces.

See [methodology](methodology.md) for evidence standards and [CONTRIBUTING](../CONTRIBUTING.md) for how to propose changes.
