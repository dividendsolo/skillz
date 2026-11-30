---
name: x-bookmarks
description: Triage your X (Twitter) bookmarks with an agent. Pull every bookmark to a Markdown file, clear them from X, then walk them one at a time with the post link and a recommendation; each one becomes an agent rule, an issue, a task, an idea, a note, or gets dropped. Use when the user says "bookmarks", "x bookmarks", "twitter bookmarks", "triage my bookmarks", "go through my bookmarks", or runs /x-bookmarks.
---

# X bookmarks triage

Bookmarks pile up because saving is free and deciding is not. This skill does
the deciding with you: every bookmark ends the session as something that
changes how you or your agents work, or it is dropped.

## 0. First run: setup

Check `scripts/x-bookmarks.py --help` runs. If `X_CLIENT_ID` is not set or no
token exists, walk the user through the setup in that help text (an X developer
app with OAuth 2.0, the callback URL, the scopes), then have them run
`scripts/x-bookmarks.py auth` themselves: it opens a browser for consent.

Then read `config.md` next to this file. If it is missing, ask the user once
where each kind of result goes (section 3) and write their answers there.

## 1. Pull, then clear

```bash
scripts/x-bookmarks.py pull
```

It writes `x-bookmarks-<date>.md` and `.json` to `X_BOOKMARKS_DIR`
(default `~/Documents/x-bookmarks`). A second pull on the same day writes
`-2.md`, so it never overwrites the first.

Count the bookmarks in the `.md` before you clear anything. Then:

```bash
scripts/x-bookmarks.py clear <the pulled .json>
```

The pulled file is the record from here on. Zero bookmarks: say so and stop.
If the user bookmarks more during the session, pull again at the end.

## 2. Walk them one at a time

One bookmark per message. Each message has:

- the post link, always
- what it says in one or two lines; for a video, transcribe it; for an image,
  read it; for a link, open it. Never summarize from the first line alone.
- a recommendation: where it goes (section 3), the exact change, and why
- then wait for the user's call

Never decide for the user, even when the answer looks obvious, and never batch
two bookmarks into one message. Do what they decide before you show the next
one. Write the decision on the bookmark's `- [ ] decision:` line in the file
(`- [x] decision: <what and where>`).

A bookmark that repeats an earlier one in the same session: say which, and
offer the same decision.

## 3. Where each one goes

Saving a bookmark into a notes app is usually where it goes to die. Prefer a
destination that changes behavior.

- **A rule agents should follow every time**: the matching skill, or the
  user's global agent rules file (`AGENTS.md`, `CLAUDE.md`). Keep their wording.
- **A thing to build or fix**: an issue in that project's tracker, written so an
  agent can pick it up: what, why (with the post link), and how to know it is done.
- **A one-off task for the user**: their task manager, due today unless they
  name a date. Include the link and the exact page to open.
- **A product idea**: their ideas list.
- **A decision, a reference, or something to remember**: their notes.
- **Nothing to do**: drop it.

The paths, repos and tools for each destination live in `config.md`.

## 4. Close

Report a table: link, decision, where it landed. Leave the files in
`X_BOOKMARKS_DIR`. List anything that waits on the user (tasks due today).
