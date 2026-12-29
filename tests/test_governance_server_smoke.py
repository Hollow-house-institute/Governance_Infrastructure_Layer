"""Minimal smoke test for the sandbox governance server.

Sandbox only. Uses temporary test accounts, not repository credentials.
"""
import http.client
import json
import os
import py_compile
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from urllib.parse import urlencode

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SERVER = os.path.join(ROOT, "governance_server.py")
STOP_PATH = os.path.join(ROOT, "STOP")
DRIFT_PATH = os.path.join(ROOT, "drift.json")
RESTORE_PATHS = [
    DRIFT_PATH,
    os.path.join(ROOT, "escalation.json"),
    os.path.join(ROOT, "runtime", "escalation", "escalation.json"),
    os.path.join(ROOT, "audits", "logs", "events.log"),
]


def _free_port():
    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    port = sock.getsockname()[1]
    sock.close()
    return port


def _request(port, method, path, body=None, headers=None):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
    conn.request(method, path, body=body, headers=headers or {})
    response = conn.getresponse()
    payload = response.read()
    header_map = {k.lower(): v for k, v in response.getheaders()}
    conn.close()
    return response.status, header_map, payload


class GovernanceServerSmokeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        py_compile.compile(SERVER, doraise=True)

        cls._tmpdir = tempfile.mkdtemp(prefix="hhi-server-smoke-")
        cls._users_file = os.path.join(cls._tmpdir, "users.json")
        with open(cls._users_file, "w", encoding="utf-8") as f:
            json.dump({}, f)
        os.environ["HHI_USERS_FILE"] = cls._users_file
        sys.path.insert(0, ROOT)
        import governance_server as server

        users = {
            "smoke-admin": {
                "password_hash": server.hash_password("smoke-admin-pass"),
                "role": "admin",
            },
            "smoke-viewer": {
                "password_hash": server.hash_password("smoke-viewer-pass"),
                "role": "viewer",
            },
            "legacy-user": {
                "password_hash": "0" * 64,
                "role": "admin",
            },
        }
        with open(cls._users_file, "w", encoding="utf-8") as f:
            json.dump(users, f)

        cls._stop_backup = None
        if os.path.exists(STOP_PATH):
            cls._stop_backup = os.path.join(cls._tmpdir, "STOP.bak")
            shutil.copy2(STOP_PATH, cls._stop_backup)
            os.remove(STOP_PATH)

        cls._file_backups = {}
        for path in RESTORE_PATHS:
            if os.path.exists(path):
                with open(path, "rb") as f:
                    cls._file_backups[path] = f.read()
        with open(DRIFT_PATH, "w", encoding="utf-8") as f:
            f.write('{"count": 0}\n')

        cls.port = _free_port()
        env = os.environ.copy()
        env["HHI_USERS_FILE"] = cls._users_file
        env["HHI_HOST"] = "127.0.0.1"
        env["HHI_PORT"] = str(cls.port)
        cls.proc = subprocess.Popen(
            [sys.executable, SERVER],
            cwd=ROOT,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        deadline = time.time() + 5
        while time.time() < deadline:
            if cls.proc.poll() is not None:
                err = cls.proc.stderr.read().decode("utf-8", "replace")
                raise RuntimeError("server exited during startup: %s" % err)
            try:
                status, _, _ = _request(cls.port, "GET", "/")
                if status:
                    break
            except OSError:
                time.sleep(0.05)
        else:
            raise RuntimeError("server did not start")

    @classmethod
    def tearDownClass(cls):
        if getattr(cls, "proc", None) and cls.proc.poll() is None:
            cls.proc.terminate()
            try:
                cls.proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                cls.proc.kill()
        for path, data in cls._file_backups.items():
            with open(path, "wb") as f:
                f.write(data)
        if cls._stop_backup and os.path.exists(cls._stop_backup):
            shutil.copy2(cls._stop_backup, STOP_PATH)
        elif os.path.exists(STOP_PATH) and not cls._stop_backup:
            os.remove(STOP_PATH)
        shutil.rmtree(cls._tmpdir, ignore_errors=True)

    def _login(self, username, password):
        body = urlencode({"username": username, "password": password})
        return _request(
            self.port,
            "POST",
            "/login",
            body=body,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )

    def test_compiles(self):
        py_compile.compile(SERVER, doraise=True)

    def test_login_session_and_query_sid_rejected(self):
        status, _, _ = self._login("smoke-admin", "wrong-password")
        self.assertEqual(status, 401)

        status, _, _ = self._login("legacy-user", "anything")
        self.assertEqual(status, 401)

        status, headers, _ = self._login("smoke-admin", "smoke-admin-pass")
        self.assertEqual(status, 302)
        cookie = headers.get("set-cookie", "")
        self.assertIn("hhi_session=", cookie)
        self.assertIn("HttpOnly", cookie)
        self.assertIn("Secure", cookie)
        self.assertIn("SameSite=Strict", cookie)
        self.assertNotIn("sid=", headers.get("location", ""))

        sid = cookie.split("hhi_session=", 1)[1].split(";", 1)[0]
        status, _, body = _request(
            self.port, "GET", "/", headers={"Cookie": "hhi_session=%s" % sid}
        )
        self.assertEqual(status, 200)
        self.assertIn(b"HHI Governance Dashboard", body)

        status, _, _ = _request(self.port, "GET", "/?sid=%s" % sid)
        self.assertEqual(status, 200)
        self.assertIn(b"Login", _request(self.port, "GET", "/")[2])

        status, _, _ = _request(self.port, "GET", "/runtime/")
        self.assertEqual(status, 401)

        status, _, _ = _request(
            self.port,
            "GET",
            "/audits/logs/events.log",
            headers={"Cookie": "hhi_session=%s" % sid},
        )
        self.assertEqual(status, 200)

        viewer_status, viewer_headers, _ = self._login("smoke-viewer", "smoke-viewer-pass")
        self.assertEqual(viewer_status, 302)
        viewer_sid = viewer_headers.get("set-cookie", "").split("hhi_session=", 1)[1].split(";", 1)[0]
        status, _, _ = _request(
            self.port,
            "GET",
            "/audits/logs/events.log",
            headers={"Cookie": "hhi_session=%s" % viewer_sid},
        )
        self.assertEqual(status, 403)

        status, headers, _ = _request(
            self.port,
            "GET",
            "/logout",
            headers={"Cookie": "hhi_session=%s" % sid},
        )
        self.assertEqual(status, 302)
        status, _, _ = _request(
            self.port,
            "GET",
            "/audits/logs/events.log",
            headers={"Cookie": "hhi_session=%s" % sid},
        )
        self.assertEqual(status, 401)

    def test_stop_authority(self):
        created = False
        if not os.path.exists(STOP_PATH):
            with open(STOP_PATH, "w", encoding="utf-8") as f:
                f.write("HALT")
            created = True
        try:
            status, _, body = _request(self.port, "GET", "/")
            self.assertEqual(status, 423)
            self.assertEqual(body, b"STOP AUTHORITY ACTIVE")
            status, _, body = self._login("smoke-admin", "smoke-admin-pass")
            self.assertEqual(status, 423)
            self.assertEqual(body, b"STOP AUTHORITY ACTIVE")
        finally:
            if created and os.path.exists(STOP_PATH):
                os.remove(STOP_PATH)


if __name__ == "__main__":
    unittest.main()
