# x-bookmarks

An agent skill that turns your X bookmarks into decisions. It saves every
bookmark to a Markdown file, clears them from X, then walks you through them one
at a time: each one becomes an agent rule, an issue, a task, an idea, a note, or
gets dropped.

## Quick start

Copy this prompt into your agent:

```text
Install the x-bookmarks skill: npx skills@latest add dividendsolo/skillz --skill x-bookmarks -g
Then run /x-bookmarks. Walk me through the X developer app setup it needs,
and ask me where each kind of result should go before the first triage.
```

Then, each week:

```text
/x-bookmarks
```

You know it worked when the session ends with a table of every bookmark, its
decision, and where it landed, and X shows no bookmarks.

## Without an agent

```bash
export X_CLIENT_ID=...          # from your X developer app
scripts/x-bookmarks.py auth     # once
scripts/x-bookmarks.py pull
scripts/x-bookmarks.py clear ~/Documents/x-bookmarks/x-bookmarks-<date>.json
```

Python 3.8+, no packages to install.

## What it costs

It uses the official X API, so you need your own X developer app and X API
credits. At X's pay-per-use prices on 2026-11-30
(https://docs.x.com/x-api/getting-started/pricing), a week of 40 bookmarks costs
about $1: $0.005 per post read, $0.010 per author read, and $0.005 to $0.010 per
bookmark removed. X gives new developer accounts free credits to start.

## License

MIT
