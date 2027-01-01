# Security Policy

This is an independent, public research repository documenting Maxim's
photography competitions. It contains documentation, data snapshots, and
small read-only research scripts. It is not affiliated with Maxim, Maxim
Next, or IVY Swimwear, and it holds no user accounts or credentials.

## Supported branch

| Branch | Supported |
|---|---|
| `main` | Yes — the only supported branch |
| Any other branch | No — work in progress, may be deleted |

Security fixes and corrections land on `main` through pull requests.

## Reporting a vulnerability or a safety issue

**Do not open a public issue** for anything security- or safety-sensitive,
including:

- A secret, token, cookie, session identifier, or credential exposed anywhere
  in this repository, its issues, pull requests, wiki, or discussions
- Private personal data published here by mistake (personal email, phone,
  home address, precise location, account identifiers)
- A script in this repo behaving unsafely (for example, sending data anywhere
  other than the public pages it documents, or ignoring rate limits)
- A way to misuse this repo's research to harass, dox, or manipulate
  contestants, judges, or voters

Instead, report privately:

1. Preferred: GitHub **private vulnerability reporting** — go to the
   repository's **Security** tab and choose **Report a vulnerability**.
   This keeps the report visible only to the maintainer until it is fixed.
2. If private reporting is unavailable, contact the maintainer
   (@daqwankoenig) through a private channel and say only that you have a
   security report for this repo — do not paste the sensitive content itself
   until a private channel is established.

Please include: what you found, where (file/URL/line), when you checked
(with timezone), and how to reproduce it — **without** including the actual
secret or private data in the report. Redact it and describe its type and
location instead.

You can expect an acknowledgement, an assessment, and — for confirmed
exposures of secrets or private data — removal from the repository and a
note in the timeline that a redaction occurred (without republishing the
content). Note that git history and forks may retain copies; if you exposed
your own credential, revoke/rotate it immediately rather than waiting for
removal here.

## Rules for everyone

- **Never post secrets in issues, pull requests, discussions, or the wiki:**
  no passwords, API keys, tokens, cookies, session IDs, HAR files, or
  authorization headers — yours or anyone else's.
- **Never post private personal data.** Public information only, per
  [CONTRIBUTING.md](CONTRIBUTING.md) and the methodology doc.
- Research here is **read-only and public**: no bypassing logins or
  security controls, no credential use, no vote manipulation, no contacting
  contestants or judges for information. Scripts in `research/` and
  `scripts/` must stay within those bounds, identify themselves honestly,
  respect rate limits (stop on HTTP 429), and never save account
  identifiers.
- If you find a vulnerability in Maxim's own systems, report it to Maxim
  through their official channels — not here, and do not exploit it to
  gather data for this repo.

## Maintainer practices

- `main` is protected: changes arrive by pull request with code-owner
  review; direct pushes and force pushes are not used.
- Contributions are reviewed for secrets, private data, and evidence
  standards before merge.
- Dependencies are kept minimal (standard-library scripts where feasible) to
  reduce supply-chain risk.
