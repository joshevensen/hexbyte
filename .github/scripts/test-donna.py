#!/usr/bin/env python3
"""Tests for plugins/orc/scripts/donna against a stub Donna server.

Standard library only, so it runs anywhere the lint runs. Each case sets what
the stub answers, runs the helper, and checks its exit code, its output and
the request the stub received. Exits non-zero on any failure.
"""

import json
import os
import subprocess
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
HELPER = REPO_ROOT / "plugins" / "orc" / "scripts" / "donna"
TOKEN = "test-token-not-real"

# path -> (status, body bytes, content type); set per case
ROUTES = {}
# requests the stub received: {method, path, headers, body}
SEEN = []


class Stub(BaseHTTPRequestHandler):
    def _handle(self):
        length = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(length) if length else b""
        SEEN.append({
            "method": self.command,
            "path": self.path,
            "headers": {k.lower(): v for k, v in self.headers.items()},
            "body": body,
        })
        status, payload, ctype = ROUTES.get((self.command, self.path), (404, b'{"message":"no route"}', "application/json"))
        self.send_response(status)
        if status != 204:
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        if status != 204:
            self.wfile.write(payload)

    do_GET = _handle
    do_POST = _handle

    def log_message(self, *args):
        pass


server = HTTPServer(("127.0.0.1", 0), Stub)
threading.Thread(target=server.serve_forever, daemon=True).start()
BASE = f"http://127.0.0.1:{server.server_port}"

failures = []


def run(*args, token=None, url=BASE):
    env = {k: v for k, v in os.environ.items() if "proxy" not in k.lower()}
    env["DONNA_URL"] = url
    env.pop("DONNA_TOKEN", None)
    if token:
        env["DONNA_TOKEN"] = token
    SEEN.clear()
    return subprocess.run([str(HELPER), *args], capture_output=True, text=True, env=env, timeout=30)


def case(name, cond, detail=""):
    if cond:
        print(f"ok   {name}")
    else:
        print(f"FAIL {name} {detail}")
        failures.append(name)


def route(method, path, status, body=b"", ctype="application/json"):
    ROUTES.clear()
    if isinstance(body, (dict, list)):
        body = json.dumps(body).encode()
    ROUTES[(method, "/api/v1/orc/" + path)] = (status, body, ctype)


task = {"id": 42, "title": "Preset discounts", "status": "draft",
        "files": [{"id": "f1", "name": "settings.html", "kind": "mockup"}]}

# next: 204 -> exit 3, nothing printed
route("GET", "code-tasks/next", 204)
r = run("next")
case("next with nothing ready exits 3", r.returncode == 3 and r.stdout == "", f"rc={r.returncode} out={r.stdout!r}")

# next: 200 -> exit 0, JSON
route("GET", "code-tasks/next", 200, task)
r = run("next")
case("next with a task exits 0 with its JSON", r.returncode == 0 and json.loads(r.stdout)["id"] == 42, f"rc={r.returncode} out={r.stdout!r}")

# get + token handling
route("GET", "code-tasks/42", 200, task)
r = run("get", "42")
case("get without DONNA_TOKEN sends no Authorization", r.returncode == 0 and "authorization" not in SEEN[0]["headers"], str(SEEN[0]["headers"] if SEEN else r.stderr))
r = run("get", "42", token=TOKEN)
case("get with DONNA_TOKEN sends it as Bearer", SEEN and SEEN[0]["headers"].get("authorization") == f"Bearer {TOKEN}")
case("the token never reaches stdout or stderr", TOKEN not in r.stdout and TOKEN not in r.stderr)
r = run("get", "42", token='bad"token')
case("a token with a quote is refused without a request", r.returncode == 1 and not SEEN)

# claim: 409 -> exit 4
route("POST", "code-tasks/42/claim", 409, {"message": "already claimed"})
r = run("claim", "42")
case("claim conflict exits 4", r.returncode == 4 and "already claimed" in r.stderr, f"rc={r.returncode} err={r.stderr!r}")
route("POST", "code-tasks/42/claim", 200, {"id": 42, "status": "building"})
r = run("claim", "42")
case("claim success exits 0 and sends a Content-Length", r.returncode == 0 and SEEN[0]["method"] == "POST" and SEEN[0]["headers"].get("content-length") == "0")

# file-get writes the bytes
route("GET", "code-tasks/42/files/f1", 200, b"<!doctype html><p>mockup</p>", "text/html")
with tempfile.TemporaryDirectory() as d:
    out = Path(d) / "settings.html"
    r = run("file-get", "42", "f1", str(out))
    case("file-get writes the attachment's bytes", r.returncode == 0 and out.read_bytes() == b"<!doctype html><p>mockup</p>", r.stderr)
    route("GET", "code-tasks/42/files/f1", 404, {"message": "gone"})
    out2 = Path(d) / "missing.html"
    r = run("file-get", "42", "f1", str(out2))
    case("file-get failure exits 1 and leaves no file", r.returncode == 1 and not out2.exists(), f"rc={r.returncode}")
    r = run("file-get", "42", "../etc", str(out2))
    case("file-get refuses a file id with a slash", r.returncode == 1 and not SEEN)
    r = run("file-get", "42", "..", str(out2))
    case("file-get refuses a file id of only dots", r.returncode == 1 and not SEEN)

    # files-post: multipart with pages[], screenshots[], note
    page = Path(d) / "settings.html"
    page.write_text("<!doctype html><p>mockup</p>")
    shot = Path(d) / "settings-empty-1280.png"
    shot.write_bytes(b"\x89PNG fake")
    note = Path(d) / "note.md"
    note.write_text("Added an error state.")
    route("POST", "code-tasks/42/files", 201, {"sent": 3})
    r = run("files-post", "42", "--page", str(page), "--screenshot", str(shot), "--note", str(note))
    body = SEEN[0]["body"] if SEEN else b""
    ctype = SEEN[0]["headers"].get("content-type", "") if SEEN else ""
    case("files-post sends multipart pages[], screenshots[] and note",
         r.returncode == 0 and ctype.startswith("multipart/form-data")
         and b'name="pages[]"; filename="settings.html"' in body
         and b'name="screenshots[]"; filename="settings-empty-1280.png"' in body
         and b'name="note"' in body and b"Added an error state." in body,
         f"rc={r.returncode} err={r.stderr!r}")

    # files-post on a ready task: 422 -> exit 5 with the message
    route("POST", "code-tasks/42/files", 422, {"message": "task 42 is ready; mockups can no longer change"})
    r = run("files-post", "42", "--page", str(page))
    case("files-post refused exits 5 with Donna's message", r.returncode == 5 and "can no longer change" in r.stderr, f"rc={r.returncode} err={r.stderr!r}")

    odd = Path(d) / "a,b;c.png"
    odd.write_bytes(b"\x89PNG fake")
    route("POST", "code-tasks/42/files", 201, {"sent": 1})
    r = run("files-post", "42", "--screenshot", str(odd))
    body = SEEN[0]["body"] if SEEN else b""
    case("files-post sends a file whose name has a comma or semicolon", r.returncode == 0 and b"fake" in body, f"rc={r.returncode} err={r.stderr!r}")

    built = Path(d) / "settings--empty--1280.png"
    built.write_bytes(b"\x89PNG built")
    route("POST", "code-tasks/42/files", 201, {"sent": 1})
    r = run("--run", "run-7f3a", "files-post", "42", "--result", str(built))
    body = SEEN[0]["body"] if SEEN else b""
    case("files-post --result sends results[] with the run ID",
         r.returncode == 0 and b'name="results[]"; filename="settings--empty--1280.png"\r\nContent-Type: image/png' in body
         and SEEN[0]["headers"].get("x-orc-run") == "run-7f3a", f"rc={r.returncode} err={r.stderr!r}")

    r = run("files-post", "42", "--result", str(built))
    case("files-post --result without --run is refused without a request", r.returncode == 1 and not SEEN)
    r = run("--run", "run-7f3a", "files-post", "42", "--result", str(built), "--page", str(page))
    case("files-post won't mix --result with mockup files", r.returncode == 1 and not SEEN)

    qf = Path(d) / "question.md"
    qf.write_text('Should `$(rm -rf ~)` presets "still" apply?\n')
    route("POST", "code-tasks/42/blocked", 200, {"status": "blocked"})
    r = run("--run", "run-7f3a", "blocked", "42", "--question-file", str(qf))
    sent = json.loads(SEEN[0]["body"]) if SEEN else {}
    case("blocked --question-file sends the text verbatim", r.returncode == 0 and sent == {"question": 'Should `$(rm -rf ~)` presets "still" apply?'}, str(sent))

    r = run("files-post", "42")
    case("files-post with nothing to send exits 1 without a request", r.returncode == 1 and not SEEN)

# pull-request: JSON body
route("POST", "code-tasks/42/pull-request", 200, {"ok": True})
r = run("pull-request", "42", "--number", "7", "--url", "https://github.com/o/r/pull/7", "--session-url", "https://claude.ai/code/s")
sent = json.loads(SEEN[0]["body"]) if SEEN else {}
case("pull-request sends number, url and session_url as JSON",
     r.returncode == 0 and sent == {"number": 7, "url": "https://github.com/o/r/pull/7", "session_url": "https://claude.ai/code/s"}, str(sent))

# blocked: JSON body, quotes survive
route("POST", "code-tasks/42/blocked", 200, {"status": "blocked"})
q = 'Should "archived" presets still apply?'
r = run("blocked", "42", "--question", q)
sent = json.loads(SEEN[0]["body"]) if SEEN else {}
case("blocked sends the question as JSON", r.returncode == 0 and sent == {"question": q}, str(sent))

# --run sends the run ID; without it, no header
route("POST", "code-tasks/42/ready", 200, {"status": "building"})
r = run("--run", "run-7f3a", "ready", "42")
case("--run sends X-Orc-Run", r.returncode == 0 and SEEN and SEEN[0]["headers"].get("x-orc-run") == "run-7f3a", str(SEEN[0]["headers"] if SEEN else r.stderr))
r = run("ready", "42")
case("no --run sends no X-Orc-Run", r.returncode == 0 and "x-orc-run" not in SEEN[0]["headers"])
r = run("--run", 'bad"id', "ready", "42")
case("--run refuses an unsafe run ID without a request", r.returncode == 1 and not SEEN)

# ready, and 403 -> exit 5
route("POST", "code-tasks/42/ready", 403, {"message": "token lacks code-tasks"})
r = run("ready", "42")
case("a 403 exits 5", r.returncode == 5, f"rc={r.returncode}")

# 5xx and unreachable host -> exit 1
route("GET", "code-tasks/next", 500, {"message": "boom"})
r = run("next")
case("a 5xx exits 1", r.returncode == 1)
r = run("next", url="http://127.0.0.1:9")
case("an unreachable host exits 1", r.returncode == 1)

# input checks
r = run("get", "abc")
case("a non-numeric id exits 1 without a request", r.returncode == 1 and not SEEN)
r = run("get", "42", url="")
case("DONNA_URL unset exits 1", r.returncode == 1 and "DONNA_URL" in r.stderr)

server.shutdown()
print(f"\n{len(failures)} failure(s).")
sys.exit(1 if failures else 0)
