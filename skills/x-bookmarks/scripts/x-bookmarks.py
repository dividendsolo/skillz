#!/usr/bin/env python3
"""x-bookmarks: save every X bookmark to a Markdown file, then clear them from X.

Usage:
  x-bookmarks.py auth            one-time browser consent, saves a token that refreshes itself
  x-bookmarks.py pull [out.md]   save every bookmark (a JSON file goes next to the .md)
  x-bookmarks.py clear <json>    remove from X every bookmark listed in a pulled JSON file

Setup:
  1. Create an app at https://developer.x.com with OAuth 2.0 user authentication.
  2. Set its callback URL to exactly http://127.0.0.1:8765/callback
  3. Give it the scopes: tweet.read users.read bookmark.read bookmark.write offline.access
  4. export X_CLIENT_ID=...       (and X_CLIENT_SECRET=... only for a confidential client)

Optional:
  X_BOOKMARKS_DIR   where pulled files go (default ~/Documents/x-bookmarks)
  X_BOOKMARKS_PORT  the callback port (default 8765; change the app's callback URL to match)
"""
import base64, hashlib, http.server, json, os, secrets, sys, time, urllib.error, urllib.parse, urllib.request, webbrowser
from datetime import datetime

CONF = os.path.join(os.environ.get("XDG_CONFIG_HOME", os.path.expanduser("~/.config")), "x-bookmarks")
TOKEN = os.path.join(CONF, "token.json")
PORT = int(os.environ.get("X_BOOKMARKS_PORT", "8765"))
REDIRECT = f"http://127.0.0.1:{PORT}/callback"
SCOPES = "tweet.read users.read bookmark.read bookmark.write offline.access"
OUT_DIR = os.path.expanduser(os.environ.get("X_BOOKMARKS_DIR", "~/Documents/x-bookmarks"))


def env(name, required=False):
    value = os.environ.get(name, "").strip()
    if required and not value:
        sys.exit(f"{name} is not set. See the setup steps: x-bookmarks.py --help")
    return value


def api(method, url, token, data=None):
    while True:
        req = urllib.request.Request(url, method=method, data=data)
        req.add_header("Authorization", f"Bearer {token}")
        try:
            with urllib.request.urlopen(req) as r:
                body = r.read()
                return json.loads(body) if body else {}
        except urllib.error.HTTPError as e:
            if e.code == 429:
                reset = int(e.headers.get("x-rate-limit-reset", time.time() + 60))
                wait = max(5, reset - int(time.time()) + 2)
                print(f"X rate limit: waiting {wait}s, then continuing")
                time.sleep(wait)
                continue
            sys.exit(f"{method} {url} -> {e.code}: {e.read().decode()[:500]}")


def token_request(form):
    cid, csec = env("X_CLIENT_ID", required=True), env("X_CLIENT_SECRET")
    req = urllib.request.Request("https://api.x.com/2/oauth2/token",
                                 data=urllib.parse.urlencode(form).encode(), method="POST")
    req.add_header("Content-Type", "application/x-www-form-urlencoded")
    if csec:
        req.add_header("Authorization", "Basic " + base64.b64encode(f"{cid}:{csec}".encode()).decode())
    try:
        with urllib.request.urlopen(req) as r:
            tok = json.loads(r.read())
    except urllib.error.HTTPError as e:
        sys.exit(f"token endpoint -> {e.code}: {e.read().decode()[:500]}")
    tok["expires_at"] = time.time() + tok.get("expires_in", 7200) - 60
    os.makedirs(CONF, exist_ok=True)
    fd = os.open(TOKEN, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        json.dump(tok, f)
    return tok


def auth():
    cid = env("X_CLIENT_ID", required=True)
    verifier = secrets.token_urlsafe(64)
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
    state = secrets.token_urlsafe(16)
    url = "https://x.com/i/oauth2/authorize?" + urllib.parse.urlencode({
        "response_type": "code", "client_id": cid, "redirect_uri": REDIRECT, "scope": SCOPES,
        "state": state, "code_challenge": challenge, "code_challenge_method": "S256"})
    got = {}

    class Callback(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            got.update({k: v[0] for k, v in q.items()})
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"Done. You can close this tab.")

        def log_message(self, *args):
            pass

    server = http.server.HTTPServer(("127.0.0.1", PORT), Callback)
    print(f"Opening the X consent page. If no browser opens, visit:\n{url}")
    webbrowser.open(url)
    while "code" not in got and "error" not in got:
        server.handle_request()
    if got.get("state") != state or "error" in got:
        sys.exit(f"auth failed: {got}")
    token_request({"grant_type": "authorization_code", "code": got["code"], "redirect_uri": REDIRECT,
                   "client_id": cid, "code_verifier": verifier})
    print(f"Token saved to {TOKEN}")


def access_token():
    if not os.path.exists(TOKEN):
        sys.exit("No token yet. Run: x-bookmarks.py auth")
    with open(TOKEN) as f:
        tok = json.load(f)
    if time.time() > tok.get("expires_at", 0) and tok.get("refresh_token"):
        tok = token_request({"grant_type": "refresh_token", "refresh_token": tok["refresh_token"],
                             "client_id": env("X_CLIENT_ID", required=True)})
    return tok["access_token"]


def free_path(stamp):
    base = os.path.join(OUT_DIR, f"x-bookmarks-{stamp}")
    n = 1
    path = f"{base}.md"
    while os.path.exists(path):
        n += 1
        path = f"{base}-{n}.md"
    return path


def pull(out_md=None):
    tok = access_token()
    me = api("GET", "https://api.x.com/2/users/me", tok)["data"]
    items, users, nxt = [], {}, None
    while True:
        params = {"max_results": 100,
                  "tweet.fields": "created_at,public_metrics,entities,note_tweet,author_id",
                  "expansions": "author_id", "user.fields": "username,name"}
        if nxt:
            params["pagination_token"] = nxt
        page = api("GET", f"https://api.x.com/2/users/{me['id']}/bookmarks?{urllib.parse.urlencode(params)}", tok)
        for u in page.get("includes", {}).get("users", []):
            users[u["id"]] = u
        items += page.get("data", [])
        nxt = page.get("meta", {}).get("next_token")
        if not nxt:
            break
    stamp = datetime.now().astimezone().strftime("%Y-%m-%d")
    out_md = out_md or free_path(stamp)
    out_json = os.path.splitext(out_md)[0] + ".json"
    os.makedirs(os.path.dirname(os.path.abspath(out_md)), exist_ok=True)
    with open(out_json, "w") as f:
        json.dump({"user": me, "users": users, "bookmarks": items}, f, indent=1)
    lines = [f"# X bookmarks, pulled {stamp}, {len(items)} items", ""]
    for n, t in enumerate(items, 1):
        u = users.get(t.get("author_id"), {})
        text = (t.get("note_tweet") or {}).get("text") or t.get("text", "")
        for link in (t.get("entities") or {}).get("urls", []):
            if link.get("expanded_url"):
                text = text.replace(link["url"], link["expanded_url"])
        url = f"https://x.com/{u.get('username', 'i')}/status/{t['id']}"
        lines += [f"## {n}. @{u.get('username', '?')} ({u.get('name', '')}), {t.get('created_at', '')[:10]}",
                  url, "", text.strip(), "", "- [ ] decision:", ""]
    with open(out_md, "w") as f:
        f.write("\n".join(lines))
    print(f"{len(items)} bookmarks -> {out_md}\n(json: {out_json})")


def clear(json_path):
    tok = access_token()
    with open(json_path) as f:
        d = json.load(f)
    uid, done = d["user"]["id"], 0
    for t in d["bookmarks"]:
        api("DELETE", f"https://api.x.com/2/users/{uid}/bookmarks/{t['id']}", tok)
        done += 1
    print(f"removed {done} bookmarks from X")


if __name__ == "__main__":
    cmd = sys.argv[1:2]
    if cmd == ["auth"]:
        auth()
    elif cmd == ["pull"]:
        pull(*sys.argv[2:3])
    elif cmd == ["clear"] and len(sys.argv) > 2:
        clear(sys.argv[2])
    else:
        sys.exit(__doc__)
