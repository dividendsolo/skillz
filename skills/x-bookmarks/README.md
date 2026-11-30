# x-bookmarks

An agent skill that turns your X bookmarks into decisions. It saves every
bookmark to a Markdown file, clears them from X, then walks you through them one
at a time: each one becomes an agent rule, an issue, a task, an idea, a note, or
gets dropped.

## Install

One command, in any terminal:

```bash
npx skills@latest add dividendsolo/skillz --skill x-bookmarks -g
```

It works in Claude Code, Codex, pi, Cursor and any agent that reads `SKILL.md`
files. Then open your agent and type:

```text
/x-bookmarks
```

The first run walks you through the one-time setup.

## One-time setup (about 5 minutes)

1. Make an app at https://developer.x.com (Projects & Apps, then your app).
2. In its "User authentication settings": turn on OAuth 2.0, set the type to
   "Native App" (a public client, no secret needed), and set the callback URL to
   exactly `http://127.0.0.1:8765/callback`.
3. Copy its Client ID and add it to your shell: `export X_CLIENT_ID=your-client-id`
4. Buy a few dollars of X API credits in the developer console (see "What it costs").
5. Your agent runs `x-bookmarks.py auth`, which opens X in your browser. Click
   Authorize once. The login saves and refreshes itself after that.

You know it worked when a session ends with a table of every bookmark, its
decision and where it landed, and X shows no bookmarks.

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
