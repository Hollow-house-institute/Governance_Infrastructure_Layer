#!/usr/bin/env python3
"""HHI governance sandbox server.

Sandbox only. Not reviewed for production use.

Session ids are stored in an HttpOnly, Secure, SameSite cookie.
Passwords are stored as salted hashlib.scrypt hashes.
A STOP file in the repository root still returns 423 STOP AUTHORITY ACTIVE.
"""
import hashlib
import hmac
import json
import os
import secrets
import subprocess
import sys
import threading
import time
from http.cookies import SimpleCookie
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
USERS_FILE = os.environ.get("HHI_USERS_FILE", os.path.join(BASE_DIR, "users.json"))
HOST = os.environ.get("HHI_HOST", "127.0.0.1")
PORT = int(os.environ.get("HHI_PORT", "8080"))
SESSION_TTL = 1800  # seconds
COOKIE_NAME = "hhi_session"

SCRYPT_N, SCRYPT_R, SCRYPT_P = 2 ** 14, 8, 1

SESSIONS = {}
SESSIONS_LOCK = threading.Lock()


def hash_password(password, salt=None):
    salt = salt or secrets.token_bytes(16)
    dk = hashlib.scrypt(
        password.encode("utf-8"),
        salt=salt,
        n=SCRYPT_N,
        r=SCRYPT_R,
        p=SCRYPT_P,
        dklen=32,
    )
    return "scrypt$%d$%d$%d$%s$%s" % (SCRYPT_N, SCRYPT_R, SCRYPT_P, salt.hex(), dk.hex())


def verify_password(password, stored):
    """Accept only salted scrypt hashes. Legacy unsalted SHA-256 hashes fail."""
    try:
        scheme, n, r, p, salt_hex, dk_hex = stored.split("$")
        if scheme != "scrypt":
            return False
        dk = hashlib.scrypt(
            password.encode("utf-8"),
            salt=bytes.fromhex(salt_hex),
            n=int(n),
            r=int(r),
            p=int(p),
            dklen=len(dk_hex) // 2,
        )
        return hmac.compare_digest(dk.hex(), dk_hex)
    except (ValueError, AttributeError, TypeError):
        return False


def load_users():
    try:
        with open(USERS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        print("User store not found: %s (set HHI_USERS_FILE)" % USERS_FILE, file=sys.stderr)
        return {}
    except (OSError, json.JSONDecodeError) as e:
        print("User store unreadable: %s" % e, file=sys.stderr)
        return {}
    return data if isinstance(data, dict) else {}


USERS = load_users()


def set_user(username, role):
    import getpass

    pw1 = getpass.getpass("New password for %s: " % username)
    pw2 = getpass.getpass("Repeat password: ")
    if not pw1 or pw1 != pw2:
        print("Passwords empty or do not match.", file=sys.stderr)
        return 1
    users = load_users()
    users[username] = {"password_hash": hash_password(pw1), "role": role}
    fd = os.open(USERS_FILE, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(users, f, indent=2)
        f.write("\n")
    print("Saved %s to %s" % (username, USERS_FILE))
    return 0


def create_session(user):
    sid = secrets.token_urlsafe(32)
    with SESSIONS_LOCK:
        SESSIONS[sid] = (user, time.time())
    return sid


def drop_session(sid):
    with SESSIONS_LOCK:
        SESSIONS.pop(sid, None)


def cookie_sid(handler):
    raw = handler.headers.get("Cookie")
    if not raw:
        return ""
    try:
        cookie = SimpleCookie()
        cookie.load(raw)
    except Exception:
        return ""
    morsel = cookie.get(COOKIE_NAME)
    return morsel.value if morsel else ""


def get_user(handler):
    sid = cookie_sid(handler)
    if not sid:
        return None
    with SESSIONS_LOCK:
        entry = SESSIONS.get(sid)
        if not entry:
            return None
        user, ts = entry
        if time.time() - ts >= SESSION_TTL:
            SESSIONS.pop(sid, None)
            return None
    return user


def user_role(user):
    return USERS.get(user, {}).get("role", "viewer") if user else None


def cookie_header(sid, max_age=SESSION_TTL):
    parts = [
        "%s=%s" % (COOKIE_NAME, sid),
        "Path=/",
        "HttpOnly",
        "Secure",
        "SameSite=Strict",
        "Max-Age=%d" % max_age,
    ]
    return "; ".join(parts)


def stop_authority_active():
    return os.path.exists(os.path.join(BASE_DIR, "STOP")) or os.path.exists("STOP")


def log_event(msg):
    try:
        os.makedirs(os.path.join(BASE_DIR, "audits", "logs"), exist_ok=True)
        with open(os.path.join(BASE_DIR, "audits", "logs", "events.log"), "a") as f:
            f.write("%d %s\n" % (int(time.time()), msg))
    except OSError:
        pass


WARNING_THRESHOLD = 1
CRITICAL_THRESHOLD = 3


def compute_level(drift_count):
    if drift_count >= CRITICAL_THRESHOLD:
        return "critical"
    if drift_count >= WARNING_THRESHOLD:
        return "warning"
    return "stable"


def bind_escalation(drift_count):
    try:
        with open(os.path.join(BASE_DIR, "runtime", "escalation", "escalation.json"), "w") as f:
            f.write(json.dumps({"count": 1 if drift_count >= CRITICAL_THRESHOLD else 0}))
    except OSError:
        pass


LOGIN_PAGE = b"""
<html><body style="background:#0f172a;color:white;padding:40px;">
<h2>Login</h2>
<form method="POST" action="/login">
<input name="username"><br><br>
<input name="password" type="password"><br><br>
<button>Login</button>
</form></body></html>
"""


class H(SimpleHTTPRequestHandler):

    def _send(self, code, body=b"", ctype="text/plain", extra=()):
        self.send_response(code)
        if body:
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
        for key, value in extra:
            self.send_header(key, value)
        self.end_headers()
        if body:
            self.wfile.write(body)

    def do_GET(self):
        path = urlparse(self.path).path

        # Stop Authority: a STOP file halts requests.
        if stop_authority_active():
            self._send(423, b"STOP AUTHORITY ACTIVE")
            return

        # Existing behavior: run the enforcement check on each GET.
        subprocess.call(
            [sys.executable, os.path.join(BASE_DIR, "runtime", "enforce.py")],
            cwd=BASE_DIR,
        )

        user = get_user(self)

        if path == "/audits/logs/events.log":
            if not user:
                self._send(401)
                return
            if user_role(user) != "admin":
                self._send(403, b"Forbidden: insufficient role")
                return
            try:
                with open(os.path.join(BASE_DIR, "audits", "logs", "events.log"), "rb") as f:
                    data = f.read()[-5000:]
            except OSError:
                self._send(404)
                return
            self._send(200, data)
            return

        if path == "/logout":
            drop_session(cookie_sid(self))
            self._send(302, extra=[("Location", "/"), ("Set-Cookie", cookie_header("", 0))])
            return

        log_event("REQUEST RECEIVED")

        try:
            with open(os.path.join(BASE_DIR, "runtime", "drift", "drift.json")) as f:
                dcount = json.load(f).get("count", 0)
            bind_escalation(dcount)
            log_event("DRIFT %s LEVEL %s" % (dcount, compute_level(dcount)))
        except (OSError, ValueError):
            pass

        if path == "/":
            if user:
                self.path = "/governance/dashboard.html"
                return super().do_GET()
            self._send(200, LOGIN_PAGE, "text/html")
            return

        if path.startswith("/governance") and not user:
            self._send(302, extra=[("Location", "/")])
            return

        if (path.startswith("/runtime") or path.startswith("/audits")) and not user:
            self._send(401)
            return

        return super().do_GET()

    def do_POST(self):
        if stop_authority_active():
            self._send(423, b"STOP AUTHORITY ACTIVE")
            return
        if urlparse(self.path).path != "/login":
            self._send(404)
            return
        try:
            length = int(self.headers.get("Content-Length", 0))
        except ValueError:
            length = 0
        if length <= 0 or length > 4096:
            self._send(400, b"Bad request")
            return
        form = parse_qs(self.rfile.read(length).decode("utf-8", "replace"))
        username = form.get("username", [""])[0]
        password = form.get("password", [""])[0]

        record = USERS.get(username)
        if record and verify_password(password, record.get("password_hash", "")):
            sid = create_session(username)
            log_event("LOGIN OK")
            self._send(302, extra=[("Location", "/"), ("Set-Cookie", cookie_header(sid))])
            return

        log_event("LOGIN FAILED")
        time.sleep(0.5)
        self._send(401, b"Invalid login")


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "--set-user":
        sys.exit(set_user(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "viewer"))
    print("Sandbox server running on http://%s:%d" % (HOST, PORT))
    ThreadingHTTPServer((HOST, PORT), H).serve_forever()
