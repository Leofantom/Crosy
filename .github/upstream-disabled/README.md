# Upstream automation (disabled in Crosy)

These files come from upstream UniClipboard. They are parked here so that they
do not run in the Crosy repository: they need upstream secrets (signing keys,
store credentials, Cloudflare, bot tokens), run expensive nightly jobs, and
include bots that auto-merge pull requests and relabel issues.

To re-enable one, move it back with `git mv` into `.github/workflows/` (or
`.github/` for `dependabot.yml`) and configure the secrets it reads.
